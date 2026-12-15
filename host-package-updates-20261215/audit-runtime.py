import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence"
EXEC = ROOT / "construct/execution"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


artifacts = json.loads((ROOT / "artifacts.json").read_text())
matrix = json.loads((EXEC / "matrix.json").read_text())
assert matrix["artifacts_sha256"] == digest(ROOT / "artifacts.json")
retry = json.loads((EXEC / "retry-matrix.json").read_text())
assert retry["artifacts_sha256"] == matrix["artifacts_sha256"]
assert retry["construct_binary_sha256"] == matrix["construct_binary_sha256"]
retried, = retry["jobs"]
assert retried["test"] == "nvme-cli" and retried["supersedes"] == "host-20261215-nvme-cli"
config = json.loads((ROOT / "run.json").read_text())
assert matrix["construct_binary_sha256"] == digest(Path(config["construct"]) / "target/release/brtest")
checked = []
attempts = []
for job in matrix["jobs"] + retry["jobs"]:
    result = json.loads((EXEC / job["name"] / "result.json").read_text())
    superseded = job["name"] == retried["supersedes"]
    expected = "FAIL" if superseded else "PARTIAL" if job["test"] == "rdma-core" else "PASS"
    assert result["verdict"] == expected, (job["test"], result)
    assert result["run_exit"] == (1 if superseded else 3 if expected == "PARTIAL" else 0)
    assert not result["env_failures"]
    if superseded:
        assert result["reasons"] == ["id-ctrl: stdout is not JSON"]
    if expected == "PARTIAL":
        assert len(result["reasons"]) == 1 and "rdma-traffic" in result["reasons"][0]
    assert all(result["audits"][name]["exit_code"] == 0 for name in
               ["validate", "judge-verify", "residue-before", "cleanup", "residue-after"]), result
    path = Path(result["run_directory"]) / "evidence.json"
    assert digest(path) == result["evidence_sha256"]
    evidence = json.loads(path.read_text())
    definition = Path(job["repo"]) / "tests" / job["test"] / "test.toml"
    assert digest(definition) == job["test_definition_sha256"]
    assert evidence["run"]["inputs"]["test"]["toml"] == definition.read_text()
    checks = {item["plan_item"]: item for item in evidence["checks"]}
    if superseded:
        assert [key for key, check in checks.items() if check["verdict"] == "FAIL"] == ["id-ctrl"]
        assert checks["id-ctrl"]["exit_code"] == 0
        assert checks["id-ctrl"]["stdout"]["text"].startswith("WARNING: 'id-ctrl' is deprecated")
    if job["name"] == retried["name"]:
        for name in ["id-ctrl", "id-ns", "ghostdog-device-name"]:
            assert checks[name]["verdict"] == "PASS" and checks[name]["exit_code"] == 0
        assert checks["id-ctrl"]["command"] == "nvme id ctrl /dev/nvme0 -o json"
    for check in job["expected_hash_checks"]:
        assert checks[check]["verdict"] == "PASS" and checks[check]["exit_code"] == 0, check
    image = artifacts["images"][job["variant"]]
    node, = evidence["nodes"]
    assert node["ami_id"] == image["ami"]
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
        "test": job["test"], "run_id": job["name"], "packages": job["packages"],
        "variant": job["variant"], "verdict": result["verdict"], "run_exit": result["run_exit"],
        "ami": node["ami_id"], "instance_id": node["instance_id"],
        "hash_checks_passed": len(job["expected_hash_checks"]),
        "native_artifact_hashes_verified": len(evidence["artifacts"]),
        "evidence_sha256": digest(path), "run_directory": str(path.parent),
        "audit_exits": {name: audit["exit_code"] for name, audit in result["audits"].items()},
        "superseded": superseded,
    }
    attempts.append(row)
    if not superseded:
        checked.append(row)
assert len(checked) == 16
assert len(attempts) == 17
(OUT / "runtime-attempts-audit.json").write_text(json.dumps(attempts, indent=2) + "\n")
(OUT / "runtime-audit.json").write_text(json.dumps(checked, indent=2) + "\n")
(OUT / "runtime-complete.json").write_text(json.dumps({
    "passed": 15, "partial": 1, "partial_reason": "RDMA traffic is outside the packaged test tools",
    "failed": 0, "cleanup_verified": True, "source_commit": artifacts["source_commit"],
    "total_attempts": 17, "preserved_failed_attempts": 1,
    "artifacts_sha256": digest(ROOT / "artifacts.json"),
    "finished_at": datetime.now(timezone.utc).isoformat(),
}, indent=2) + "\n")
print("Verified 15 PASS results and the declared RDMA-only PARTIAL, including all hashes and audits.")
