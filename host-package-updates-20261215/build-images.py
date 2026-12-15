import base64
import concurrent.futures
from datetime import datetime, timezone
import fnmatch
import hashlib
import json
from pathlib import Path
import subprocess
import time
import tomllib
import urllib.request

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "run.json").read_text())
PRODUCT = Path(CONFIG["product"])
BUILD_ID = "hostupdates20261215"
OUT = ROOT / "evidence"
PATTERNS = {
    "libffi": ["libffi.so.*"],
    "libinih": ["libinih.so.*"],
    "libtss2": ["libtss2-*.so.*"],
    "readline": ["libreadline.so.*"],
    "ethtool": ["ethtool"],
    "iproute": ["ip", "ss", "tc", "rdma"],
    "kmod": ["kmod"],
    "makedumpfile": ["makedumpfile"],
    "nvme-cli": ["nvme", "libnvme3.so.*"],
    "strace": ["strace"],
    "xfsprogs": ["mkfs.xfs", "xfs_io", "xfs_db", "xfs_repair", "xfs_spaceman"],
    "rdma-core": ["ibv_devices", "ibv_devinfo", "libibverbs.so.*", "libefa-rdmav*.so"],
    "ecs-agent": ["amazon-ecs-agent"],
    "aws-otel-collector": ["aws-otel-collector"],
}


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = path.with_suffix(path.suffix + ".pending")
    pending.write_text(json.dumps(value, indent=2) + "\n")
    pending.replace(path)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def command(label, argv, cwd):
    log = OUT / f"{label}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    receipt = {"argv": argv, "cwd": str(cwd), "started": datetime.now(timezone.utc).isoformat()}
    with log.open("w") as output:
        result = subprocess.run(argv, cwd=cwd, stdout=output, stderr=subprocess.STDOUT)
    receipt.update(exit_code=result.returncode, finished=datetime.now(timezone.utc).isoformat(),
                   log_sha256=digest(log))
    save(log.with_suffix(".json"), receipt)
    print(json.dumps(receipt), flush=True)
    result.check_returncode()


def extract(checkout, arch, package, requested):
    version = "8.3" if package == "readline" else requested
    rpms = list((checkout / "build/rpms" / package).glob(f"bottlerocket-{package}-{version}-*.{arch}.rpm"))
    assert len(rpms) == 1, [str(path) for path in rpms]
    rpm, = rpms
    fields = subprocess.check_output([
        "rpm", "-qp", "--qf", "%{NAME}\t%{VERSION}\t%{RELEASE}\t%{ARCH}\n", str(rpm),
    ], text=True).strip().split("\t")
    assert fields[1] == version and fields[3] == arch
    directory = OUT / "packaged" / arch / package
    directory.mkdir(parents=True, exist_ok=True)
    payload = directory / "payload.cpio"
    with payload.open("wb") as output:
        subprocess.run(["rpm2cpio", str(rpm)], stdout=output, check=True)
    with payload.open("rb") as source:
        subprocess.run(["cpio", "-idu", "--no-absolute-filenames"], cwd=directory,
                       stdin=source, capture_output=True, check=True)
    payload.unlink()
    sysroot = directory / f"{arch}-bottlerocket-linux-gnu/sys-root"
    files = []
    for path in sysroot.rglob("*"):
        if path.is_symlink() or not path.is_file():
            continue
        if not any(fnmatch.fnmatch(path.name, pattern) for pattern in PATTERNS[package]):
            continue
        elf = subprocess.check_output(["readelf", "-h", str(path)], text=True)
        machine = next(line.split(":", 1)[1].strip() for line in elf.splitlines() if "Machine:" in line)
        assert machine == ("AArch64" if arch == "aarch64" else "Advanced Micro Devices X86-64")
        files.append({"host_path": "/" + str(path.relative_to(sysroot)), "sha256": digest(path),
                      "elf_machine": machine})
    assert files, package
    receipt = {
        "package": package, "architecture": arch, "version": version, "requested": requested,
        "rpm": str(rpm), "rpm_identity": fields, "rpm_sha256": digest(rpm), "files": files,
    }
    if package == "nvme-cli":
        binary = sysroot / "usr/sbin/nvme"
        dynamic = subprocess.check_output(["readelf", "-d", str(binary)], text=True)
        assert "Shared library: [libnvme3.so." in dynamic
        assert any(Path(item["host_path"]).name.startswith("libnvme3.so.") for item in files)
        receipt["dynamic_dependencies"] = [line.strip() for line in dynamic.splitlines() if "(NEEDED)" in line]
    save(directory / "identity.json", receipt)
    return receipt


def registry_index():
    registry = json.loads((OUT / "registry.json").read_text())["registry"]
    request = urllib.request.Request(
        f"http://{registry}/v2/bottlerocket-core-kit/manifests/v18.1.1",
        headers={"Accept": "application/vnd.oci.image.index.v1+json"},
    )
    with urllib.request.urlopen(request) as response:
        index = json.load(response)
        header = response.headers.get("Docker-Content-Digest")
    canonical = hashlib.sha256(json.dumps(index, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return {"registry": registry, "index": index, "registry_digest": header,
            "canonical_index_sha256": canonical}


def build_variant(variant, identities, publication):
    directory = ROOT / "variants" / variant
    make = [
        "cargo", "make", "-e", f"BUILDSYS_VARIANT={variant}", "-e", "BUILDSYS_ARCH=x86_64",
        "-e", f"BUILDSYS_VERSION_BUILD={BUILD_ID}", "-e", "BUILDSYS_UPSTREAM_SOURCE_FALLBACK=true",
        "-e", "PUBLISH_REGIONS=us-west-2", "-e", "NO_PROGRESS=true", "-e", "BUILDSYS_JOBS=4",
    ]
    command(f"variants/{variant}-install", ["cargo", "make", "install-twoliter"], directory)
    command(f"variants/{variant}-update", ["./tools/twoliter/twoliter", "update"], directory)
    lockfile = directory / "Twoliter.lock"
    (OUT / f"variants/{variant}-Twoliter.lock").write_bytes(lockfile.read_bytes())
    lock = tomllib.loads(lockfile.read_text())
    expected_kernel = json.loads((OUT / "kernel-reuse.json").read_text())
    for name, expected in [("bottlerocket-kernel-kit", expected_kernel), ("bottlerocket-core-kit", publication)]:
        kit, = [kit for kit in lock["kit"] if kit["name"] == name]
        assert base64.b64decode(kit["digest"]).hex() == expected["canonical_index_sha256"]
    assert lock["sdk"]["version"] == "0.84.0"
    command(f"variants/{variant}-build", make, directory)
    image_dir = directory / f"build/images/x86_64-{variant}/1.71.0-{BUILD_ID}"
    inventory_file = image_dir / "application-inventory.json"
    inventory = json.loads(inventory_file.read_text())["Content"]
    (OUT / f"variants/{variant}-application-inventory.json").write_bytes(inventory_file.read_bytes())
    verified = []
    for identity in identities:
        if identity["architecture"] != "x86_64":
            continue
        rpm = Path(identity["rpm"])
        matches = [item for item in inventory if item["PackageId"].split("@")[0] == rpm.name]
        if not matches:
            continue
        found, = matches
        assert found["PackageId"] == rpm.name + "@sha256:" + identity["rpm_sha256"]
        imported = directory / "build/external-kits/bottlerocket/bottlerocket-core-kit/x86_64/Packages" / identity["package"] / rpm.name
        assert digest(imported) == identity["rpm_sha256"]
        verified.append(identity)
    needed = {
        "aws-k8s-1.37": set(CONFIG["packages"]) - {"libtss2", "strace", "ecs-agent", "aws-otel-collector", "libffi"},
        "aws-dev": {"strace", "libffi", "aws-otel-collector", "makedumpfile"},
        "aws-mantle-1": {"libtss2"}, "aws-ecs-4": {"ecs-agent"},
    }[variant]
    assert needed <= {item["package"] for item in verified}, (variant, needed, verified)
    save(OUT / f"variants/{variant}-rpm-identity.json", verified)
    prefix = f"bottlerocket-{variant}-x86_64-1.71.0-{BUILD_ID}"
    disks = [image_dir / f"{prefix}.img.lz4"]
    data = image_dir / f"{prefix}-data.img.lz4"
    if data.exists():
        disks.append(data)
    hashes = {disk.name: digest(disk) for disk in disks}
    combined = hashlib.sha256(json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    ami_name = f"bottlerocket-{variant}-{BUILD_ID}-{combined}"
    assert len(ami_name) <= 128
    disk_identity = {"variant": variant, "disks": hashes, "combined_sha256": combined, "ami_name": ami_name}
    save(OUT / f"variants/{variant}-disk-identity.json", disk_identity)
    command(f"variants/{variant}-ami", make + ["-e", f"PUBLISH_AMI_NAME={ami_name}", "ami"], directory)
    files = [path for path in (directory / "build/images").rglob(f"*{BUILD_ID}*amis.json")
             if path.is_file() and not path.is_symlink()]
    assert len(files) == 1, files
    images = json.loads(files[0].read_text())
    assert images[CONFIG["region"]]["name"] == ami_name
    ami = images[CONFIG["region"]]["id"]
    observed = json.loads(subprocess.check_output([
        "aws", "--region", CONFIG["region"], "ec2", "describe-images", "--image-ids", ami, "--output", "json",
    ], text=True))["Images"]
    actual, = observed
    assert actual["OwnerId"] == CONFIG["account"] and actual["Architecture"] == "x86_64"
    assert actual["State"] == "available" and not actual["Public"] and actual["Name"] == ami_name
    receipt = {"variant": variant, "ami_output_file": str(files[0]), "images": images,
               "disk_identity": disk_identity, "aws_image": actual}
    save(OUT / f"variants/{variant}-ami-output.json", receipt)
    return {"variant": variant, "ami": ami, "packages": verified, "aws_image": actual}


if __name__ == "__main__":
    results = json.loads((OUT / "build-x86_64-final.json").read_text())
    assert len(results) == 14 and all(row["exit_code"] == 0 for row in results)
    subprocess.run(["git", "diff", "--check"], cwd=PRODUCT, check=True)
    paths = subprocess.check_output(["git", "diff", "--name-only"], cwd=PRODUCT, text=True).splitlines()
    paths += subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard"],
                                     cwd=PRODUCT, text=True).splitlines()
    changes = []
    for relative in paths:
        path = PRODUCT / relative
        assert relative == "Cargo.lock" or any(
            relative.startswith(f"packages/{package}/")
            for package in CONFIG["packages"] if package not in CONFIG["already_in_base"])
        if path.exists():
            assert path.read_bytes() == (Path(CONFIG["arm"]) / relative).read_bytes()
            changes.append({"path": relative, "sha256": digest(path)})
        else:
            assert not (Path(CONFIG["arm"]) / relative).exists()
            changes.append({"path": relative, "deleted": True})
    save(OUT / "source/changed-files.json", changes)
    commits = []
    for package, version in CONFIG["packages"].items():
        if package in CONFIG["already_in_base"]:
            continue
        paths = [f"packages/{package}"]
        if package == "nvme-cli":
            paths.append("Cargo.lock")
        subprocess.run(["git", "add", "--", *paths], cwd=PRODUCT, check=True)
        message = ROOT / f"{package}-commit.txt"
        body = f"Update to {version} and refresh the source SHA-512 digest.\n"
        if package == "nvme-cli":
            body += "\nPackage the integrated libnvme3 shared library and built-in plugins.\nDrop the dependency on the separately packaged libnvme 1.x library.\n"
        if package == "libtss2":
            body += "\nVerify the archive with the release signer's published maintainer key.\n"
        if package == "iproute":
            body += "\nRefresh the existing maintainer key with its new signing subkey.\n"
        if package == "rdma-core":
            body += "\nExclude the new Broadcom library, keeping the EFA-only provider set.\n"
        message.write_text(f"packages: update {package} to {version}\n\n" + body)
        subprocess.run(["git", "-c", "commit.gpgsign=false", "commit", "--signoff", "--file", str(message)],
                       cwd=PRODUCT, check=True)
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PRODUCT, text=True).strip()
        assert subprocess.check_output(["git", "log", "-1", "--format=%G?"], cwd=PRODUCT, text=True).strip() == "N"
        commits.append({"package": package, "version": version, "commit": commit})
    assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=PRODUCT, text=True)
    save(OUT / "commits.json", commits)
    (OUT / "source/change.patch").write_bytes(subprocess.check_output(
        ["git", "diff", CONFIG["starting_head"], "HEAD"], cwd=PRODUCT))
    command("core-kit", ["make", "build", "ARCH=x86_64", "UPSTREAM_SOURCE_FALLBACK=true"], PRODUCT)
    command("core-publish", ["make", "publish", "VENDOR=local"], PRODUCT)
    publication = registry_index()
    save(OUT / "core-kit-publication.json", publication)
    identities = []
    for package, version in CONFIG["packages"].items():
        identities.append(extract(PRODUCT, "x86_64", package, version))
    save(OUT / "package-identities.json", identities)
    artifacts = {"account": CONFIG["account"], "region": CONFIG["region"], "arch": "x86_64",
                 "source_commit": commits[-1]["commit"], "images": {}}
    variants = ["aws-k8s-1.37", "aws-dev", "aws-mantle-1", "aws-ecs-4"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(build_variant, variant, identities, publication): variant for variant in variants}
        for future in concurrent.futures.as_completed(futures):
            image = future.result()
            artifacts["images"][image["variant"]] = image
            save(ROOT / "artifacts.json", artifacts)
    save(OUT / "artifacts-ready.json", {"ready": True, "artifacts_path": str(ROOT / "artifacts.json"),
                                       "artifacts_sha256": digest(ROOT / "artifacts.json"),
                                       "source_commit": commits[-1]["commit"]})
    while not (OUT / "build-aarch64-final.json").exists():
        time.sleep(5)
    arm_results = json.loads((OUT / "build-aarch64-final.json").read_text())
    assert len(arm_results) == 14 and all(row["exit_code"] == 0 for row in arm_results)
    save(OUT / "package-builds-final.json", results + arm_results)
    for package, version in CONFIG["packages"].items():
        identities.append(extract(Path(CONFIG["arm"]), "aarch64", package, version))
    save(OUT / "package-identities.json", identities)
