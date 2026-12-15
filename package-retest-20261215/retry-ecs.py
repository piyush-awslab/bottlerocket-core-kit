import importlib.util
import json
from pathlib import Path
import shutil
import time

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("driver", ROOT / "run-construct.py")
driver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(driver)
support = driver.support
execution = ROOT / "construct/execution"
original = "retest-20261215-ecs"
while not (execution / original / "result.json").exists():
    time.sleep(3)
result = json.loads((execution / original / "result.json").read_text())
assert result["verdict"] == "FAIL" and result["reasons"] == ["ecs-exec: exit 255, expected 0"]
assert all(row["exit_code"] == 0 for row in result["audits"].values())
evidence = json.loads((Path(result["run_directory"]) / "evidence.json").read_text())
checks = {check["plan_item"]: check for check in evidence["checks"]}
assert checks["ecs-exec"]["exit_code"] == 255
assert "SessionManagerPlugin is not found" in checks["ecs-exec"]["stderr"]["text"]
source = Path(driver.CONFIG["host_run"]) / "construct/tools/session-manager-plugin"
destination = ROOT / "construct/tools/session-manager-plugin"
assert source.is_file() and not destination.exists()
missing = shutil.which("session-manager-plugin", path=support.ENV["PATH"])
assert missing is None
shutil.copy2(source, destination)
assert support.digest(source) == support.digest(destination)
preflight = execution / "ecs-retry-preflight"
version = support.command([str(destination), "--version"], preflight, "plugin-version", 60)
assert version["exit_code"] == 0
support.save(preflight / "plugin-recovery.json", {
    "source": str(source), "destination": str(destination),
    "sha256": support.digest(destination), "original_path_lookup": missing,
    "restored_path_lookup": shutil.which("session-manager-plugin", path=support.ENV["PATH"]),
    "version_receipt": version,
    "original_failure": checks["ecs-exec"]["stderr"]["text"],
    "original_evidence_sha256": result["evidence_sha256"],
    "product_and_test_definition_unchanged": True,
})
artifacts = json.loads((ROOT / "artifacts.json").read_text())
job = driver.prepare("ecs-retry1", "ecs", "aws-ecs-4", ["ecs-agent"], artifacts)
initial_matrix = json.loads((execution / "matrix.json").read_text())
first = next(row for row in initial_matrix["jobs"] if row["name"] == original)
assert job["test_definition_sha256"] == first["test_definition_sha256"]
job["supersedes"] = original
support.save(execution / "retry-matrix.json", {"jobs": [job], "reason": "Restore the missing build-host Session Manager plugin; repeat the unchanged ECS test on the same AMI."})
validation = support.command(
    [str(driver.BRTEST), "--repo", job["repo"], "list", "--format", "json"],
    execution / job["name"], "definition-validation", 60)
assert validation["exit_code"] == 0
support.worker(job)
retry = json.loads((execution / job["name"] / "result.json").read_text())
support.save(ROOT / "evidence/runtime-retry-results.json", [retry])
print(json.dumps({"run_id": job["name"], "verdict": retry["verdict"], "run_exit": retry["run_exit"]}), flush=True)
