from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parent
LOGS = ROOT / "driver"
LOGS.mkdir(exist_ok=True)
required = ["evidence/runtime-results.json", "evidence/package-builds-final.json"]
while not all((ROOT / name).exists() for name in required):
    time.sleep(5)
for name in ["audit-runtime.py", "cleanup.py", "prepare-report.py"]:
    argv = ["python3", str(ROOT / name)]
    started = datetime.now(timezone.utc).isoformat()
    with (LOGS / (name + ".log")).open("w") as output:
        result = subprocess.run(argv, stdout=output, stderr=subprocess.STDOUT)
    record = {"argv": argv, "started": started,
              "finished": datetime.now(timezone.utc).isoformat(),
              "exit_code": result.returncode}
    (LOGS / (name + ".json")).write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record), flush=True)
    result.check_returncode()
print("Testing, independent audit, cleanup and evidence export finished; ready for PR review.", flush=True)
