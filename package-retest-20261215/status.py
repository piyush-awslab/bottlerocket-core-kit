from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
print(datetime.now(timezone.utc).isoformat())
for arch in ["x86_64", "aarch64"]:
    folder = ROOT / "evidence" / f"build-{arch}"
    rows = [json.loads(p.read_text()) for p in folder.glob("*.json")]
    failed = [(r["package"], r["exit_code"]) for r in rows if r["exit_code"]]
    active = [p.stem for p in folder.glob("*.log") if not p.with_suffix(".json").exists()]
    print(f"{arch}: {len(rows)}/28 complete; active={active}; failures={failed}")
for stage in ["core-kit", "core-publish"]:
    path = ROOT / "evidence" / f"{stage}.json"
    if path.exists():
        print(stage, json.loads(path.read_text())["exit_code"])
images = ROOT / "artifacts.json"
if images.exists():
    print("AMIs ready:", sorted(json.loads(images.read_text())["images"]))
for path in sorted((ROOT / "evidence/variants").glob("*-build.json")):
    print(path.stem, json.loads(path.read_text())["exit_code"])
errors = ROOT / "evidence/variant-errors.json"
if errors.exists():
    print("Initial preparation errors:", [(row["variant"], row["error"].split("(", 1)[0])
                                         for row in json.loads(errors.read_text())])
    print("Preparation recovery complete:", (ROOT / "evidence/inventory-check-recovery.json").exists())
for path in sorted((ROOT / "evidence/variants").glob("*-ami.log")):
    if not path.with_suffix(".json").exists():
        print("Registering AMI:", path.stem)
matrix = ROOT / "construct/execution/matrix.json"
if matrix.exists():
    counts = Counter()
    jobs = json.loads(matrix.read_text())["jobs"]
    retry = matrix.with_name("retry-matrix.json")
    retries = json.loads(retry.read_text())["jobs"] if retry.exists() else []
    superseded = {job["supersedes"] for job in retries}
    for job in jobs + retries:
        directory = ROOT / "construct/execution" / job["name"]
        result = directory / "result.json"
        before = directory / "result-before-audits.json"
        if result.exists() or before.exists():
            row = json.loads((result if result.exists() else before).read_text())
            if job["name"] not in superseded:
                counts[row["verdict"]] += 1
            notes = row.get("reasons", []) if row["verdict"] in {"FAIL", "PARTIAL"} else []
            print(job["label"], row["verdict"], notes,
                  "audited" if result.exists() else "auditing",
                  "(original attempt)" if job["name"] in superseded else "")
        else:
            counts["running"] += 1
    print("Latest runtime totals:", dict(counts))
