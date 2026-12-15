import concurrent.futures
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"


def retry(rows):
    results = []
    for row in rows:
        if row["exit_code"] == 0:
            results.append(row)
            continue
        directory = EVIDENCE / f"build-{row['arch']}-retry"
        directory.mkdir(exist_ok=True)
        log = directory / f"{row['package']}.log"
        updated = {**row, "log": str(log), "started": datetime.now(timezone.utc).isoformat(),
                   "retry_of": row["log"]}
        with log.open("w") as output:
            process = subprocess.run(row["command"], cwd=row["cwd"],
                                     env={**os.environ, **row["environment"]},
                                     stdout=output, stderr=subprocess.STDOUT)
        updated.update(exit_code=process.returncode, finished=datetime.now(timezone.utc).isoformat())
        log.with_suffix(".json").write_text(json.dumps(updated, indent=2) + "\n")
        print(json.dumps(updated), flush=True)
        results.append(updated)
    return results


def finish_arch(arch):
    packages = json.loads((ROOT / "run.json").read_text())["packages"]
    paths = [EVIDENCE / f"build-{arch}/{package}.json" for package in packages]
    while not all(path.exists() for path in paths):
        time.sleep(5)
    results = retry([json.loads(path.read_text()) for path in paths])
    assert len(results) == 14 and all(row["exit_code"] == 0 for row in results), results
    (EVIDENCE / f"build-{arch}-final.json").write_text(json.dumps(results, indent=2) + "\n")
    if arch == "x86_64":
        subprocess.run(["python3", str(ROOT / "build-images.py")], check=True)
    return results


with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    jobs = [pool.submit(finish_arch, arch) for arch in ["x86_64", "aarch64"]]
    results = [row for job in jobs for row in job.result()]
assert len(results) == 28 and all(row["exit_code"] == 0 for row in results), results
