import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "run.json").read_text())
evidence_commit = sys.argv[1]
assert re.fullmatch("[0-9a-f]{40}", evidence_commit)
current = json.loads(subprocess.check_output([
    "gh", "pr", "view", "12", "--repo", "piyush-awslab/bottlerocket-core-kit",
    "--json", "body,headRefOid,title,url",
], text=True))
original = json.loads((ROOT / "evidence/preflight/pr.json").read_text())
assert current["body"] == original["body"], "Preserve intervening PR-description changes."
assert current["headRefOid"] == CONFIG["source_commit"]
description = original["body"].split("**Testing done:**", 1)[0]
description = re.sub(r"\[Package update build/runtime evidence before standalone libnvme removal\]\([^)]+\)\.", "", description)
base = f"https://github.com/piyush-awslab/bottlerocket-core-kit/blob/{evidence_commit}/{ROOT.name}"
testing = (ROOT / "pr-testing.md").read_text()
testing = re.sub(r"\]\(([^)]+)\)", lambda m: f"]({m[1] if '://' in m[1] else base + '/' + m[1]})", testing)
history = (
    "Earlier immutable evidence: "
    "[initial Kubernetes/AWS runs](https://github.com/piyush-awslab/bottlerocket-core-kit/tree/"
    "71cc7dd20d5040acc8ee70b5975648e0c3a5aaf1) · "
    "[system-package runs and original NVMe failure/retry](https://github.com/piyush-awslab/"
    "bottlerocket-core-kit/blob/71cc7dd20d5040acc8ee70b5975648e0c3a5aaf1/"
    "host-package-updates-20261215/README.md) · "
    "[standalone libnvme removal checks](https://github.com/piyush-awslab/bottlerocket-core-kit/"
    "blob/ff13cb2c037a2e8145a459ad4ca8e1a88b2b8d48/libnvme-removal-20261215/README.md).\n"
)
terms = original["body"].split("**Terms of contribution:**", 1)[1]
body = (description.strip() + f"\n\n[Latest complete testing report]({base}/README.md).\n\n"
        "**Testing done:**\n\n" + testing + "\n" + history +
        "\n**Terms of contribution:**\n" + terms)
assert len(body) < 65000, len(body)
assert "27 unsigned commits" in body
assert "conformance was skipped" in body.lower()
assert len(re.findall(r"^### .*: (?:PASS|PARTIAL)$", body, re.M)) == 28
(ROOT / "pr-body.md").write_text(body)
(ROOT / "evidence/pr-prepared.json").write_text(json.dumps({
    "source_commit": CONFIG["source_commit"], "evidence_commit": evidence_commit,
    "body_characters": len(body), "package_sections": 28,
    "commands_precede_output_excerpts": True,
    "conformance_skipped_at_user_request": True,
}, indent=2) + "\n")
print(f"Prepared {len(body)} characters with 28 package sections and command/output pairs.")
