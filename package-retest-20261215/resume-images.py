import concurrent.futures
import importlib.util
import json
from pathlib import Path
import shutil
import time

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("images", ROOT / "build-images.py")
images = importlib.util.module_from_spec(spec)
spec.loader.exec_module(images)
config = images.CONFIG
out = ROOT / "evidence"
errors = json.loads((out / "variant-errors.json").read_text())
assert {row["variant"] for row in errors} == {"aws-k8s-1.32", "aws-k8s-1.33"}
archive = out / "variants/initial-inventory-check"
archive.mkdir()
for minor in [32, 33]:
    variant = f"aws-k8s-1.{minor}"
    inventory = json.loads((out / f"variants/{variant}-application-inventory.json").read_text())["Content"]
    names = {item["Name"] for item in inventory}
    old_required = {"readline", f"kubelet-1.{minor}", f"ecr-credential-provider-1.{minor}",
                    "makedumpfile", "iproute", "xfsprogs", "aws-signing-helper",
                    "aws-iam-authenticator", "nvme-cli", "libinih", "ethtool", "rdma-core", "kmod"}
    assert old_required - names == {"readline"}
    assert json.loads((out / f"variants/{variant}-build.json").read_text())["exit_code"] == 0
    for path in (out / "variants").glob(variant + "-*"):
        if path.is_file():
            shutil.move(path, archive / path.name)
identities = json.loads((out / "package-identities.json").read_text())
publication = json.loads((out / "core-kit-publication.json").read_text())
recovered = {}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    futures = [pool.submit(images.build_variant, f"aws-k8s-1.{minor}", identities, publication)
               for minor in [32, 33]]
    for future in concurrent.futures.as_completed(futures):
        image = future.result()
        recovered[image["variant"]] = image
        images.save(out / "recovered-images.json", recovered)
initial = json.loads((ROOT / "driver/initial-image-driver.json").read_text())
while True:
    try:
        command = (Path("/proc") / str(initial["pid"]) / "cmdline").read_bytes().split(b"\0")
        if command[:2] != [part.encode() for part in initial["argv"]]:
            break
    except FileNotFoundError:
        break
    time.sleep(5)
errors = json.loads((out / "variant-errors.json").read_text())
assert {row["variant"] for row in errors} == {"aws-k8s-1.32", "aws-k8s-1.33"}
artifacts = json.loads((ROOT / "artifacts.json").read_text())
assert len(artifacts["images"]) == 7
artifacts["images"].update(recovered)
images.save(ROOT / "artifacts.json", artifacts)
assert len(artifacts["images"]) == 9
images.save(out / "inventory-check-recovery.json", {
    "variants": ["aws-k8s-1.32", "aws-k8s-1.33"],
    "initial_image_builds_passed": True,
    "cause": "The preparation driver incorrectly required Readline in older variants whose selected tests do not use it.",
    "fix": "Require the four Kubernetes/AWS packages plus nvme-cli for each minor; require host-test packages on 1.37 where those tests run.",
    "runtime_assertions_changed": False,
    "product_changes": False,
    "original_receipts": "evidence/variants/initial-inventory-check",
})
images.save(out / "artifacts-ready.json", {
    "ready": True, "artifacts_path": str(ROOT / "artifacts.json"),
    "artifacts_sha256": images.digest(ROOT / "artifacts.json"),
    "source_commit": config["source_commit"],
})
paths = [out / f"build-{arch}" / f"{package}.json"
         for arch in ["x86_64", "aarch64"] for package in config["packages"]]
while not all(path.exists() for path in paths):
    time.sleep(5)
results = [json.loads(path.read_text()) for path in paths]
assert len(results) == 56 and all(row["exit_code"] == 0 for row in results)
images.save(out / "package-builds-final.json", results)
identities += [images.extract(Path(config["arm"]), "aarch64", package, version)
               for package, version in config["packages"].items()]
images.save(out / "package-identities.json", identities)
print("Recovered both image inventory checks; nine AMIs and 56 package checks are ready.", flush=True)
