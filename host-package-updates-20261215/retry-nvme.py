import importlib.util
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
EXEC = ROOT / "construct/execution"
spec = importlib.util.spec_from_file_location("support", ROOT / "construct/run-parallel.py")
support = importlib.util.module_from_spec(spec)
spec.loader.exec_module(support)
matrix = json.loads((EXEC / "matrix.json").read_text())
original, = [job for job in matrix["jobs"] if job["test"] == "nvme-cli"]
result = json.loads((EXEC / original["name"] / "result-before-audits.json").read_text())
assert result["verdict"] == "FAIL" and result["reasons"] == ["id-ctrl: stdout is not JSON"]
job = json.loads(json.dumps(original))
job["name"] += "-v3"
lane = ROOT / "construct/lanes/nvme-cli-v3"
shutil.copytree(Path(original["repo"]), lane, ignore=shutil.ignore_patterns("runs"))
job["repo"] = str(lane)
definition = lane / "tests/nvme-cli/test.toml"
text = definition.read_text()
assert '"nvme", "id-ctrl"' in text and '"nvme", "id-ns"' in text
text = text.replace('"nvme", "id-ctrl"', '"nvme", "id", "ctrl"')
text = text.replace('"nvme", "id-ns"', '"nvme", "id", "ns"')
artifacts = json.loads((ROOT / "artifacts.json").read_text())
root_device = artifacts["images"]["aws-k8s-1.37"]["aws_image"]["RootDeviceName"].removeprefix("/dev/")
text += f"""
[[check]]
id = "ghostdog-device-name"
kind = "functional"
purpose = "Bottlerocket's device-name helper still parses the legacy binary Identify Controller output"
context = "host"
argv = ["ghostdog", "ebs-device-name", "/dev/nvme0n1"]
expect = {{ exit = 0, stdout-trimmed-equals = "XVD_DEVICE_NAME={root_device}" }}
"""
definition.write_text(text)
job["test_definition_sha256"] = support.digest(definition)
job["argv"] = [str(lane) if arg == original["repo"] else
               job["name"] if arg == original["name"] else
               "eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5" if arg == "construct-ecs-node" else arg
               for arg in original["argv"]]
job["supersedes"] = original["name"]
support.save(EXEC / "retry-matrix.json", {
    "jobs": [job], "artifacts_sha256": matrix["artifacts_sha256"],
    "construct_binary_sha256": matrix["construct_binary_sha256"],
    "reason": "The legacy aliases warn on stderr, which apiclient exec merges into stdout. Use current syntax while retaining the JSON expectations, and exercise ghostdog's separate binary-output consumer.",
})
support.worker(job)
print((EXEC / job["name"] / "result.json").read_text())
