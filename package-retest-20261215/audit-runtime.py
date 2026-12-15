import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone
import subprocess
import time

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence"
EXEC = ROOT / "construct/execution"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


artifacts = json.loads((ROOT / "artifacts.json").read_text())
matrix = json.loads((EXEC / "matrix.json").read_text())
assert matrix["artifacts_sha256"] == digest(ROOT / "artifacts.json")
config = json.loads((ROOT / "run.json").read_text())
assert matrix["construct_binary_sha256"] == digest(Path(config["construct"]) / "target/release/brtest")
supplemental_path = OUT / "supplemental-cleanup/summary.json"
if not supplemental_path.exists():
    subprocess.run(["python3", str(ROOT / "audit-warm-cleanup.py")], check=True)
supplemental = json.loads(supplemental_path.read_text())
assert supplemental["all_success"] and len(supplemental["clusters"]) == 6
cluster_audits = {item["run_id"]: item for item in supplemental["clusters"]}
while not (OUT / "runtime-retry-results.json").exists():
    time.sleep(5)
retry_matrix = json.loads((EXEC / "retry-matrix.json").read_text())
superseded_runs = {job["supersedes"] for job in retry_matrix["jobs"]}
jobs = matrix["jobs"] + retry_matrix["jobs"]
checked = []
attempts = []
assert matrix["conformance_skipped_at_user_request"]
for job in jobs:
    result = json.loads((EXEC / job["name"] / "result.json").read_text())
    superseded = job["name"] in superseded_runs
    expected = "FAIL" if superseded else "PARTIAL" if job["test"] == "rdma-core" else "PASS"
    assert result["verdict"] == expected, (job["test"], result)
    assert result["run_exit"] == (1 if superseded else 3 if expected == "PARTIAL" else 0)
    assert not result["env_failures"]
    if superseded:
        assert job["test"] == "ecs"
        assert result["reasons"] == ["ecs-exec: exit 255, expected 0"]
    if expected == "PARTIAL":
        assert len(result["reasons"]) == 1 and "rdma-traffic" in result["reasons"][0]
    assert all(result["audits"][name]["exit_code"] == 0 for name in
               ["validate", "judge-verify"]), result
    for name in ["residue-before", "cleanup", "residue-after"]:
        code = result["audits"][name]["exit_code"]
        if code != 0:
            assert job["test"] == "kubernetes" and code == 7, result
            stdout = (EXEC / job["name"] / (name + ".stdout")).read_text()
            assert "KubectlUnauthorized" in stdout and "not checked: KubeObject" in stdout
            assert cluster_audits[job["name"]]["supplemental_residue_exit"] == 0
    path = Path(result["run_directory"]) / "evidence.json"
    assert digest(path) == result["evidence_sha256"]
    if job["test"] == "kubernetes":
        assert digest(path) == cluster_audits[job["name"]]["original_evidence_sha256"]
    evidence = json.loads(path.read_text())
    definition = Path(job["repo"]) / "tests" / job["test"] / "test.toml"
    assert digest(definition) == job["test_definition_sha256"]
    assert evidence["run"]["inputs"]["test"]["toml"] == definition.read_text()
    checks = {item["plan_item"]: item for item in evidence["checks"]}
    if superseded:
        assert [key for key, check in checks.items() if check["verdict"] == "FAIL"] == ["ecs-exec"]
        assert checks["ecs-exec"]["exit_code"] == 255
        assert "SessionManagerPlugin is not found" in checks["ecs-exec"]["stderr"]["text"]
    if job["test"] == "nvme-cli":
        for name in ["id-ctrl", "id-ns", "ghostdog-device-name"]:
            assert checks[name]["verdict"] == "PASS" and checks[name]["exit_code"] == 0
        assert checks["id-ctrl"]["command"] == "nvme id ctrl /dev/nvme0 -o json"
    for check in job["expected_hash_checks"]:
        assert checks[check]["verdict"] == "PASS" and checks[check]["exit_code"] == 0, check
    image = artifacts["images"][job["variant"]]
    node, = evidence["nodes"]
    assert node["ami_id"] == image["ami"]
    assert node["arch"] == "x86_64" and node["variant"] == job["variant"]
    assert node["os"]["apiclient_get_os"]["build_id"] == config["build_id"]
    for package in job["packages"]:
        row, = [row for row in evidence["packages"] if row["name"] == package]
        identity, = [row for row in image["packages"] if row["package"] == package]
        assert row["to_version"] == identity["version"]
    for artifact in evidence["artifacts"]:
        assert digest(path.parent / artifact["path"]) == artifact["sha256"]
    if job["test"] == "kubernetes":
        for name in ["node-ready", "pod-runs", "pod-log", "ecr-pull"]:
            assert checks[name]["verdict"] == "PASS"
        pod = json.loads(checks["ecr-pull"]["stdout"]["text"])
        assert pod["status"]["phase"] == "Succeeded" and not pod["spec"].get("imagePullSecrets")
        assert all(item["imagePullPolicy"] == "Always" for item in pod["spec"]["containers"])
        ready = json.loads(checks["node-ready"]["stdout"]["text"])
        assert pod["spec"]["nodeName"] == ready["metadata"]["name"]
        assert node["instance_id"] in ready["spec"]["providerID"]
    row = {
        "test": job["test"], "label": job["label"], "run_id": job["name"], "packages": job["packages"],
        "variant": job["variant"], "verdict": result["verdict"], "run_exit": result["run_exit"],
        "ami": node["ami_id"], "instance_id": node["instance_id"],
        "hash_checks_passed": len(job["expected_hash_checks"]),
        "native_artifact_hashes_verified": len(evidence["artifacts"]),
        "evidence_sha256": digest(path), "run_directory": str(path.parent),
        "audit_exits": {name: audit["exit_code"] for name, audit in result["audits"].items()},
        "supplemental_cluster_cleanup": cluster_audits.get(job["name"]),
        "superseded": superseded,
    }
    attempts.append(row)
    if not superseded:
        checked.append(row)
assert len(checked) == 22
assert len(attempts) == 23
(OUT / "runtime-attempts-audit.json").write_text(json.dumps(attempts, indent=2) + "\n")
(OUT / "runtime-audit.json").write_text(json.dumps(checked, indent=2) + "\n")
(OUT / "runtime-complete.json").write_text(json.dumps({
    "passed": 21, "partial": 1, "partial_reason": "RDMA traffic is outside the packaged test tools",
    "failed": 0, "cleanup_verified": True, "source_commit": artifacts["source_commit"],
    "total_attempts": 23, "preserved_failed_attempts": 1, "conformance_skipped_at_user_request": True,
    "artifacts_sha256": digest(ROOT / "artifacts.json"),
    "finished_at": datetime.now(timezone.utc).isoformat(),
}, indent=2) + "\n")
print("Verified 21 PASS results and the declared RDMA-only PARTIAL, including all hashes and audits.")
