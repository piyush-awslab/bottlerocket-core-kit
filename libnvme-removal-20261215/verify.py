import concurrent.futures
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile

OUT = Path(__file__).resolve().parent
REPO = Path("/home/fedora/Repositories/runs/package-updates-20261214/repos/bottlerocket-core-kit")
PREVIOUS = Path("/home/fedora/Repositories/runs/host-package-updates-20261215")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def command(argv):
    return subprocess.check_output(argv, cwd=REPO, text=True)


def inspect_rpm(path):
    return {
        "path": str(path.relative_to(REPO)),
        "sha256": digest(path),
        "name": command(["rpm", "-qp", "--qf", "%{NAME}", str(path)]),
        "requires": command(["rpm", "-qp", "--requires", str(path)]).splitlines(),
    }


assert json.loads((OUT / "kit-build.json").read_text())["exit_code"] == 0
metadata = json.loads(command(["cargo", "metadata", "--offline", "--locked", "--format-version", "1"]))
assert "libnvme" not in {p["name"] for p in metadata["packages"]}
assert "nvme-cli" in {p["name"] for p in metadata["packages"]}
print("PASS: locked offline Cargo dependency graph excludes standalone libnvme")

kit = REPO / "build/kits/bottlerocket-core-kit"
rpms = sorted((kit / "x86_64/Packages").glob("**/*.rpm"))
assert rpms
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    packages = list(pool.map(inspect_rpm, rpms))
assert not any(p["name"].startswith("bottlerocket-libnvme") for p in packages)
old_dependency = re.compile(r"bottlerocket-libnvme|libnvme(?:-mi)?\.so")
assert not any(old_dependency.search(r) for p in packages for r in p["requires"])
print(f"PASS: rebuilt kit contains {len(packages)} RPMs and no standalone libnvme RPM")
print("PASS: no rebuilt-kit RPM requires standalone libnvme or its old shared libraries")

previous = next(p for p in json.loads((PREVIOUS / "evidence/package-identities.json").read_text())
                if p["package"] == "nvme-cli" and p["architecture"] == "x86_64")
nvme, = [p for p in packages if p["name"] == "bottlerocket-nvme-cli"]
assert nvme["sha256"] == previous["rpm_sha256"]
files = command(["rpm", "-qpl", str(REPO / nvme["path"])]).splitlines()
assert any(p.endswith("/libnvme3.so.1.0.0") for p in files)
assert any(p.endswith("/usr/sbin/nvme") for p in files)
nvme["files"] = files
print("PASS: nvme-cli RPM still ships nvme and libnvme3.so.1.0.0")
print("PASS: nvme-cli RPM SHA-256 matches the previously Construct-tested RPM")
print(nvme["sha256"])

inventories = []
for path in sorted((PREVIOUS / "evidence/variants").glob("*-application-inventory.json")):
    content = json.loads(path.read_text())["Content"]
    assert not any(item["Name"] == "libnvme" for item in content)
    installed, = [item for item in content if item["Name"] == "nvme-cli"]
    assert installed["PackageId"].endswith("@sha256:" + nvme["sha256"])
    inventories.append({"path": str(path), "sha256": digest(path), "nvme": installed})
assert len(inventories) == 4
print("PASS: all four previously tested image inventories already omit standalone libnvme")

archives = []
for path in sorted(kit.glob("*.tar")):
    with tarfile.open(path) as archive:
        index = json.load(archive.extractfile("./index.json"))
        manifest, = index["manifests"]
        image = json.load(archive.extractfile("./blobs/sha256/" + manifest["digest"].split(":")[1]))
        archived_rpms = {}
        for layer in image["layers"]:
            blob = archive.extractfile("./blobs/sha256/" + layer["digest"].split(":")[1])
            with tarfile.open(fileobj=blob, mode="r:") as payload:
                for member in payload:
                    if member.isfile() and member.name.endswith(".rpm"):
                        archived_rpms[Path(member.name).name] = hashlib.file_digest(
                            payload.extractfile(member), "sha256").hexdigest()
        expected_rpms = {Path(p["path"]).name: p["sha256"] for p in packages}
        assert archived_rpms == expected_rpms
    archives.append({"path": str(path.relative_to(REPO)), "sha256": digest(path),
                     "index": index, "rpms": archived_rpms})
assert archives
print("PASS: packaged OCI kit contains exactly the audited RPMs, with matching SHA-256 hashes")
command(["git", "diff", "--check"])
(OUT / "verification.json").write_text(json.dumps({
    "build": json.loads((OUT / "kit-build.json").read_text()),
    "source": json.loads((OUT / "source-before-build.json").read_text()),
    "kit_architecture": "x86_64",
    "packages": packages,
    "archives": archives,
    "previous_image_inventories": inventories,
    "new_cloud_runtime_run": False,
    "reason": "The removed package was absent from the tested images; the nvme-cli RPM is byte-identical.",
}, indent=2) + "\n")
