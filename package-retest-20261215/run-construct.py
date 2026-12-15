import concurrent.futures
import importlib.util
import json
from pathlib import Path
import shutil
import time

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "run.json").read_text())
TEST_ROOT = ROOT / "construct"
EXEC = TEST_ROOT / "execution"
BRTEST = Path(CONFIG["construct"]) / "target/release/brtest"
spec = importlib.util.spec_from_file_location("support", TEST_ROOT / "run-parallel.py")
support = importlib.util.module_from_spec(spec)
spec.loader.exec_module(support)
save, digest = support.save, support.digest
CASES = [
    ("ethtool", "ethtool", "aws-k8s-1.37", ["ethtool"]),
    ("iproute", "iproute", "aws-k8s-1.37", ["iproute"]),
    ("kmod", "kmod", "aws-k8s-1.37", ["kmod"]),
    ("kdump", "kdump", "aws-dev", ["makedumpfile"]),
    ("nvme-cli", "nvme-cli", "aws-k8s-1.37", ["nvme-cli"]),
    ("strace", "strace", "aws-dev", ["strace"]),
    ("xfsprogs", "xfsprogs", "aws-k8s-1.37", ["xfsprogs"]),
    ("libtss2", "libtss2", "aws-mantle-1", ["libtss2"]),
    ("readline", "readline", "aws-k8s-1.37", ["readline"]),
    ("libffi", "libffi", "aws-dev", ["libffi"]),
    ("libinih", "libinih", "aws-k8s-1.37", ["libinih"]),
    ("rdma-core", "rdma-core", "aws-k8s-1.37", ["rdma-core"]),
    ("ecs", "ecs", "aws-ecs-4", ["ecs-agent"]),
    ("aws-otel-collector", "aws-otel-collector", "aws-dev", ["aws-otel-collector"]),
    ("ephemeral-storage", "ephemeral-storage", "aws-k8s-1.37", ["xfsprogs"]),
    ("signing-helper", "aws-signing-helper", "aws-k8s-1.37", ["aws-signing-helper"]),
]
for minor in range(32, 38):
    CASES.append((f"kubernetes-1-{minor}", "kubernetes", f"aws-k8s-1.{minor}",
                  [f"kubernetes-1.{minor}", f"ecr-credential-provider-1.{minor}",
                   "aws-iam-authenticator", "aws-signing-helper"]))


def prepare(label, test, variant, packages, artifacts):
    image = artifacts["images"][variant]
    lane = TEST_ROOT / "lanes" / label
    assert not lane.exists()
    shutil.copytree(TEST_ROOT / "test-repo", lane)
    definition = lane / "tests" / test / "test.toml"
    text = definition.read_text()
    expected_checks = []
    for package in packages:
        identity, = [item for item in image["packages"] if item["package"] == package]
        for index, file in enumerate(identity["files"]):
            check_id = f"{package.replace('.', '-')}-artifact-{index}"
            expected_checks.append(check_id)
            text += f"""
[[check]]
id = "{check_id}"
kind = "version-proof"
purpose = "the running {package} file matches the exact built RPM bytes"
context = "host"
argv = ["sha256sum", "{file['host_path']}"]
expect = {{ exit = 0, stdout-trimmed-equals = "{file['sha256']}  {file['host_path']}" }}
"""
            if test == "kdump":
                text += 'boot = "armed"\n'
    definition.write_text(text)
    name = "retest-20261215-" + label
    argv = [str(BRTEST), "--repo", str(lane), "run", test,
            "--ami", image["ami"], "--region", CONFIG["region"], "--run-id", name]
    for package in packages:
        version = "8.3" if package == "readline" else CONFIG["packages"][package]
        argv += ["--expect", f"{package}={version}"]
    if test == "kubernetes":
        minor = variant.removeprefix("aws-k8s-").replace(".", "-")
        argv += ["--cluster", f"construct-warm-{minor}"]
    elif test == "ecs":
        argv += ["--cluster", "construct-ecs-warm", "--instance-profile", "construct-ecs-node"]
    else:
        argv += ["--instance-profile", CONFIG["instance_profile"]]
    return {"name": name, "repo": str(lane), "argv": argv, "test": test,
            "label": label, "variant": variant, "packages": packages,
            "expected_hash_checks": expected_checks, "test_definition_sha256": digest(definition)}


def prelaunch(artifacts):
    requests = {
        "caller": ("sts", "get-caller-identity"),
        "images": ("ec2", "describe-images", "--image-ids",
                   *(image["ami"] for image in artifacts["images"].values())),
        "instances": ("ec2", "describe-instances", "--filters",
                      "Name=instance-state-name,Values=pending,running,stopping,shutting-down"),
        "quota": ("service-quotas", "get-service-quota", "--service-code", "ec2",
                  "--quota-code", "L-1216C47A"),
    }
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        pending = {name: pool.submit(support.aws, name, *args) for name, args in requests.items()}
        actual = {name: future.result() for name, future in pending.items()}
    assert actual["caller"]["Account"] == CONFIG["account"]
    assert len(actual["images"]["Images"]) == 9
    for image in actual["images"]["Images"]:
        assert image["OwnerId"] == CONFIG["account"] and not image["Public"]
        assert image["State"] == "available" and image["Architecture"] == "x86_64"
    instances = [instance for reservation in actual["instances"]["Reservations"]
                 for instance in reservation["Instances"] if instance.get("InstanceLifecycle") != "spot"]
    types = sorted({instance["InstanceType"] for instance in instances})
    metadata = support.aws("instance-types", "ec2", "describe-instance-types", "--instance-types", *types)
    cpus = {item["InstanceType"]: item["VCpuInfo"]["DefaultVCpus"] for item in metadata["InstanceTypes"]}
    current = sum(cpus[item["InstanceType"]] for item in instances if item["InstanceType"][0] in "acdhimrtz")
    added = 36 + 8 + 20 * 2
    quota = actual["quota"]["Quota"]["Value"]
    assert current + added <= quota
    save(EXEC / "prelaunch/summary.json", {"standard_vcpu_current": current,
                                          "standard_vcpu_added": added, "quota": quota,
                                          "new_eks_clusters": 0, "conformance_skipped": True})


if __name__ == "__main__":
    assert CONFIG["skip_conformance"] and len(CASES) == CONFIG["runtime_lanes"] == 22
    ready_path = ROOT / "evidence/artifacts-ready.json"
    while not ready_path.exists():
        time.sleep(5)
    ready = json.loads(ready_path.read_text())
    assert ready["ready"] and digest(Path(ready["artifacts_path"])) == ready["artifacts_sha256"]
    frozen = EXEC / "artifacts.json"
    frozen.write_bytes(Path(ready["artifacts_path"]).read_bytes())
    artifacts = json.loads(frozen.read_text())
    assert artifacts["source_commit"] == CONFIG["source_commit"]
    build = json.loads((ROOT / "evidence/preflight/construct.json").read_text())
    assert build["exit_code"] == 0 and not build["status_before"] and not build["status_after"]
    assert digest(BRTEST) == build["binary_sha256"]
    prelaunch(artifacts)
    jobs = [prepare(*case, artifacts) for case in CASES]
    for job in jobs:
        validation = support.command(
            [str(BRTEST), "--repo", job["repo"], "list", "--format", "json"],
            EXEC / job["name"], "definition-validation", 60)
        assert validation["exit_code"] == 0, job["label"]
    save(EXEC / "matrix.json", {"jobs": jobs, "construct_source_head": build["head"],
                               "construct_binary_sha256": digest(BRTEST), "artifacts_sha256": digest(frozen),
                               "conformance_skipped_at_user_request": True})
    save(EXEC / "status.json", {"state": "running", "jobs": [job["name"] for job in jobs]})
    with concurrent.futures.ThreadPoolExecutor(max_workers=22) as pool:
        futures = {pool.submit(support.worker, job): job for job in jobs}
        for future in concurrent.futures.as_completed(futures):
            job = futures[future]
            try:
                future.result()
                result = json.loads((EXEC / job["name"] / "result.json").read_text())
                print(json.dumps({"test": job["label"], "verdict": result["verdict"],
                                  "run_exit": result["run_exit"], "reasons": result.get("reasons")}), flush=True)
            except Exception as error:
                print(json.dumps({"test": job["label"], "worker_error": repr(error)}), flush=True)
    results = []
    for job in jobs:
        result_path = EXEC / job["name"] / "result.json"
        if not result_path.exists():
            results.append({"test": job["label"], "error": "worker did not finish"})
            continue
        result = json.loads(result_path.read_text())
        result.update(test=job["test"], label=job["label"], packages=job["packages"], variant=job["variant"])
        results.append(result)
    save(ROOT / "evidence/runtime-results.json", results)
    save(EXEC / "status.json", {"state": "complete", "results": results})
