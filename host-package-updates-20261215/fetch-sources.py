import concurrent.futures
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile
import tomllib
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "run.json").read_text())
PRODUCT = Path(CONFIG["product"])


def fetch(item):
    name, target = item
    package = PRODUCT / "packages" / name
    spec = (package / f"{name}.spec").read_text()
    old = re.search(r"^Version:\s+(\S+)", spec, re.M)[1]
    if name == "ecs-agent":
        old = re.search(r"^%global agent_gover (\S+)", spec, re.M)[1]
    manifest = tomllib.loads((package / "Cargo.toml").read_text())
    records = []
    destination = ROOT / "sources" / name
    destination.mkdir(exist_ok=True)
    for entry in manifest["package"]["metadata"]["build-package"]["external-files"]:
        url = entry["url"]
        filename = entry.get("path", Path(urlparse(url).path).name)
        if name not in CONFIG["already_in_base"]:
            assert old in url
            url = url.replace(old, target)
            filename = filename.replace(old, target)
        path = destination / filename
        result = subprocess.run(
            ["curl", "--fail", "--location", "--retry", "2", "--silent", "--show-error",
             "--output", str(path), url], capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(f"{name}: {url}: {result.stderr}")
        sha = hashlib.sha512(path.read_bytes()).hexdigest()
        if name in CONFIG["already_in_base"]:
            assert sha == entry["sha512"], (name, filename)
        records.append({"old_url": entry["url"], "url": url, "filename": filename,
                        "sha512": sha, "bytes": path.stat().st_size})
    archive = destination / records[0]["filename"]
    unpacked = destination / "unpacked"
    unpacked.mkdir(exist_ok=False)
    with tarfile.open(archive) as stream:
        stream.extractall(unpacked, filter="data")
    source, = unpacked.iterdir()
    result = {"package": name, "from_version": old, "target_version": target,
              "already_in_base": name in CONFIG["already_in_base"],
              "source": str(source), "files": records}
    (ROOT / f"evidence/source/{name}.json").write_text(json.dumps(result, indent=2) + "\n")
    print(name, "downloaded and hashed", flush=True)
    return result


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futures = {name: pool.submit(fetch, (name, target))
                   for name, target in CONFIG["packages"].items()}
        results = []
        for name, future in futures.items():
            try:
                results.append(future.result())
            except Exception as error:
                results.append({"package": name, "error": str(error)})
                print(name, "ERROR", str(error), flush=True)
    (ROOT / "evidence/source-downloads.json").write_text(json.dumps(results, indent=2) + "\n")
