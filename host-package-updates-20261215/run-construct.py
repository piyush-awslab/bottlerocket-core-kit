import concurrent.futures
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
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
    ("ethtool", "aws-k8s-1.37", ["ethtool"]),
    ("iproute", "aws-k8s-1.37", ["iproute"]),
    ("kmod", "aws-k8s-1.37", ["kmod"]),
    ("kdump", "aws-dev", ["makedumpfile"]),
    ("nvme-cli", "aws-k8s-1.37", ["nvme-cli"]),
    ("strace", "aws-dev", ["strace"]),
    ("xfsprogs", "aws-k8s-1.37", ["xfsprogs"]),
    ("libtss2", "aws-mantle-1", ["libtss2"]),
    ("readline", "aws-k8s-1.37", ["readline"]),
    ("libffi", "aws-dev", ["libffi"]),
    ("libinih", "aws-k8s-1.37", ["libinih"]),
    ("rdma-core", "aws-k8s-1.37", ["rdma-core"]),
    ("ecs", "aws-ecs-4", ["ecs-agent"]),
    ("aws-otel-collector", "aws-dev", ["aws-otel-collector"]),
    ("ephemeral-storage", "aws-k8s-1.37", ["xfsprogs"]),
    ("kubernetes", "aws-k8s-1.37", []),
]


def prepare(test, variant, packages, artifacts):
    image = artifacts["images"][variant]
    lane = TEST_ROOT / "lanes" / test
    assert not lane.exists()
    shutil.copytree(TEST_ROOT / "test-repo", lane)
    definition = lane / "tests" / test / "test.toml"
    text = definition.read_text()
    if test == "ephemeral-storage":
        assert 'argv = ["xfs_info", "/mnt/.ephemeral"]' in text
        text = text.replace('argv = ["xfs_info", "/mnt/.ephemeral"]',
                            'argv = ["xfs_spaceman", "-c", "info", "/mnt/.ephemeral"]')
        text = text.replace("xfs_info shows the data stripe", "xfs_spaceman info shows the data stripe")
    expected_checks = []
    for package in packages:
        identity, = [item for item in image["packages"] if item["package"] == package]
        for index, file in enumerate(identity["files"]):
            check_id = f"{package}-artifact-{index}"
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
    name = "host-20261215-" + test
    argv = [str(BRTEST), "--repo", str(lane), "run", test,
            "--ami", image["ami"], "--region", CONFIG["region"], "--run-id", name]
    for package in packages:
        version = "8.3" if package == "readline" else CONFIG["packages"][package]
        argv += ["--expect", f"{package}={version}"]
    if test == "kubernetes":
        argv += ["--cluster", "construct-warm-1-37",
                 "--expect", "kubernetes-1.37=1.37.1",
                 "--expect", "ecr-credential-provider-1.37=1.37.1"]
    elif test == "ecs":
        argv += ["--cluster", "construct-ecs-warm", "--instance-profile", "construct-ecs-node"]
    else:
        argv += ["--instance-profile", "construct-ecs-node"]
    return {"name": name, "repo": str(lane), "argv": argv, "test": test,
            "variant": variant, "packages": packages, "expected_hash_checks": expected_checks,
            "test_definition_sha256": digest(definition)}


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
    assert len(actual["images"]["Images"]) == 4
    for image in actual["images"]["Images"]:
        assert image["OwnerId"] == CONFIG["account"] and not image["Public"]
        assert image["State"] == "available" and image["Architecture"] == "x86_64"
    instances = [instance for reservation in actual["instances"]["Reservations"]
                 for instance in reservation["Instances"] if instance.get("InstanceLifecycle") != "spot"]
    types = sorted({instance["InstanceType"] for instance in instances})
    metadata = support.aws("instance-types", "ec2", "describe-instance-types", "--instance-types", *types)
    cpus = {item["InstanceType"]: item["VCpuInfo"]["DefaultVCpus"] for item in metadata["InstanceTypes"]}
    current = sum(cpus[item["InstanceType"]] for item in instances if item["InstanceType"][0] in "acdhimrtz")
    added = 36 + 8 + 14 * 2
    quota = actual["quota"]["Quota"]["Value"]
    assert current + added <= quota
    save(EXEC / "prelaunch/summary.json", {"standard_vcpu_current": current,
                                          "standard_vcpu_added": added, "quota": quota})


if __name__ == "__main__":
    EXEC.mkdir(exist_ok=True)
    ready_path = ROOT / "evidence/artifacts-ready.json"
    while not ready_path.exists():
        time.sleep(5)
    ready = json.loads(ready_path.read_text())
    assert ready["ready"] and digest(Path(ready["artifacts_path"])) == ready["artifacts_sha256"]
    frozen = EXEC / "artifacts.json"
    frozen.write_bytes(Path(ready["artifacts_path"]).read_bytes())
    artifacts = json.loads(frozen.read_text())
    build = json.loads((ROOT / "evidence/preflight/construct.json").read_text())
    assert build["exit_code"] == 0 and not build["status_before"] and not build["status_after"]
    assert digest(BRTEST) == build["binary_sha256"]
    prelaunch(artifacts)
    jobs = [prepare(*case, artifacts) for case in CASES]
    save(EXEC / "matrix.json", {"jobs": jobs, "construct_source_head": build["head"],
                               "construct_binary_sha256": digest(BRTEST), "artifacts_sha256": digest(frozen)})
    save(EXEC / "status.json", {"state": "running", "jobs": [job["name"] for job in jobs]})
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        futures = {pool.submit(support.worker, job): job for job in jobs}
        for future in concurrent.futures.as_completed(futures):
            job = futures[future]
            try:
                future.result()
                result = json.loads((EXEC / job["name"] / "result.json").read_text())
                print(json.dumps({"test": job["test"], "verdict": result["verdict"],
                                  "run_exit": result["run_exit"], "reasons": result.get("reasons")}), flush=True)
            except Exception as error:
                print(json.dumps({"test": job["test"], "worker_error": repr(error)}), flush=True)
    results = []
    for job in jobs:
        result_path = EXEC / job["name"] / "result.json"
        if not result_path.exists():
            results.append({"test": job["test"], "error": "worker did not finish"})
            continue
        result = json.loads(result_path.read_text())
        result.update(test=job["test"], packages=job["packages"], variant=job["variant"])
        evidence_path = Path(result["run_directory"]) / "evidence.json"
        if evidence_path.exists():
            evidence = json.loads(evidence_path.read_text())
            checks = {check["plan_item"]: check for check in evidence["checks"]}
            result["hash_checks_passed"] = all(
                checks.get(check, {}).get("verdict") == "PASS" for check in job["expected_hash_checks"])
            result["artifact_hashes_valid"] = all(
                digest(evidence_path.parent / item["path"]) == item["sha256"] for item in evidence["artifacts"])
        results.append(result)
    save(ROOT / "evidence/runtime-results.json", results)
    save(EXEC / "status.json", {"state": "complete", "results": results})
