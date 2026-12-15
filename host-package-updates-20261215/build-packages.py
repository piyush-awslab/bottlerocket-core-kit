import concurrent.futures
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "run.json").read_text())


def build_arch(arch, checkout):
    directory = ROOT / "evidence" / f"build-{arch}"
    results = []
    for package in CONFIG["packages"]:
        environment = os.environ.copy()
        environment.update(ARCH=arch, PACKAGE=package.replace(".", "_"))
        command = [
            "make", "twoliter", "build-package", "-e",
            "BUILDSYS_UPSTREAM_SOURCE_FALLBACK=true", "-e", "BUILDSYS_JOBS=4",
        ]
        started = datetime.now(timezone.utc).isoformat()
        log = directory / f"{package}.log"
        with log.open("w") as output:
            process = subprocess.run(
                command, cwd=checkout, env=environment,
                stdout=output, stderr=subprocess.STDOUT,
            )
        receipt = {
            "package": package, "arch": arch, "command": command,
            "environment": {"ARCH": arch, "PACKAGE": environment["PACKAGE"]},
            "cwd": checkout, "started": started,
            "finished": datetime.now(timezone.utc).isoformat(),
            "exit_code": process.returncode, "log": str(log),
        }
        (directory / f"{package}.json").write_text(json.dumps(receipt, indent=2) + "\n")
        results.append(receipt)
        print(json.dumps(receipt), flush=True)
    return results


with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    jobs = [
        pool.submit(build_arch, "x86_64", CONFIG["product"]),
        pool.submit(build_arch, "aarch64", CONFIG["arm"]),
    ]
    results = [result for job in jobs for result in job.result()]
(ROOT / "evidence/package-builds.json").write_text(json.dumps(results, indent=2) + "\n")
raise SystemExit(any(result["exit_code"] for result in results))
