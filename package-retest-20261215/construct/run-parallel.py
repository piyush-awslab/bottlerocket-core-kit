#!/usr/bin/env python3
"""Run the prepared Construct lanes after the parent publishes exact artifacts."""

import argparse
import concurrent.futures
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
EXEC = ROOT / "execution"
BRTEST = Path("/home/fedora/Repositories/bottlerocket-construct/target/release/brtest")
REGION = "us-west-2"
ACCOUNT = "858688938258"
ENV = {**os.environ, "PATH": f"{ROOT / 'tools'}:{os.environ['PATH']}", "AWS_PAGER": ""}


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n")
    temporary.replace(path)


def command(argv, directory, name, timeout=None):
    directory.mkdir(parents=True, exist_ok=True)
    record = {"argv": argv, "started_at": now()}
    save(directory / f"{name}.command.json", record)
    with (directory / f"{name}.stdout").open("wb") as stdout:
        with (directory / f"{name}.stderr").open("wb") as stderr:
            try:
                result = subprocess.run(argv, env=ENV, stdout=stdout, stderr=stderr, timeout=timeout)
                record["exit_code"] = result.returncode
            except subprocess.TimeoutExpired:
                record.update(exit_code=None, error=f"timeout after {timeout}s")
    record["finished_at"] = now()
    record["stdout_sha256"] = digest(directory / f"{name}.stdout")
    record["stderr_sha256"] = digest(directory / f"{name}.stderr")
    save(directory / f"{name}.command.json", record)
    return record


def aws(label, *args):
    directory = EXEC / "prelaunch"
    result = command(["aws", *args, "--region", REGION, "--output", "json"], directory, label, 60)
    if result["exit_code"] != 0:
        raise RuntimeError(f"{label} failed: inspect {directory / (label + '.stderr')}")
    return json.loads((directory / f"{label}.stdout").read_text())


def prelaunch(artifacts):
    requests = {
        "identity": ("sts", "get-caller-identity"),
        "images": ("ec2", "describe-images", "--image-ids",
                   *(image["ami"] for image in artifacts["images"].values())),
        "instances": ("ec2", "describe-instances", "--filters",
                      "Name=instance-state-name,Values=pending,running,stopping,shutting-down"),
        "clusters": ("eks", "list-clusters"),
        "ec2-quota": ("service-quotas", "get-service-quota", "--service-code", "ec2",
                      "--quota-code", "L-1216C47A"),
        "eks-quota": ("service-quotas", "get-service-quota", "--service-code", "eks",
                      "--quota-code", "L-1194D53C"),
    }
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futures = {label: pool.submit(aws, label, *args) for label, args in requests.items()}
        replies = {label: future.result() for label, future in futures.items()}
    if replies["identity"]["Account"] != ACCOUNT:
        raise RuntimeError("AWS identity changed from the authorized preflight account")
    returned = {image["ImageId"]: image for image in replies["images"]["Images"]}
    for minor, image in artifacts["images"].items():
        actual = returned[image["ami"]]
        if (actual["OwnerId"], actual["Architecture"], actual["State"]) != (ACCOUNT, "x86_64", "available"):
            raise RuntimeError(f"AMI {minor} is not an available x86_64 image in the expected account")
    instances = [
        instance for reservation in replies["instances"]["Reservations"]
        for instance in reservation["Instances"] if instance.get("InstanceLifecycle") != "spot"
    ]
    types = sorted({instance["InstanceType"] for instance in instances})
    metadata = aws("instance-types", "ec2", "describe-instance-types", "--instance-types", *types)
    cpus = {item["InstanceType"]: item["VCpuInfo"]["DefaultVCpus"] for item in metadata["InstanceTypes"]}
    standard = sum(cpus[item["InstanceType"]] for item in instances
                   if item["InstanceType"][0] in "acdhimrtz")
    summary = {
        "checked_at": now(), "standard_vcpu_current": standard, "standard_vcpu_added": 86,
        "standard_vcpu_quota": replies["ec2-quota"]["Quota"]["Value"],
        "eks_current": len(replies["clusters"]["clusters"]), "eks_added": 6,
        "eks_quota": replies["eks-quota"]["Quota"]["Value"],
        "note": "Quota headroom does not reserve EC2 physical capacity.",
    }
    save(EXEC / "prelaunch" / "summary.json", summary)
    if standard + 86 > summary["standard_vcpu_quota"] or summary["eks_current"] + 6 > summary["eks_quota"]:
        raise RuntimeError("The full parallel matrix no longer fits observed quota headroom")


def frozen_inputs():
    receipt_path = ROOT / "artifacts-ready.json"
    while not receipt_path.exists():
        save(EXEC / "status.json", {"state": "waiting-for-artifacts", "updated_at": now(),
                                   "receipt": str(receipt_path)})
        time.sleep(10)
    receipt_bytes = receipt_path.read_bytes()
    receipt = json.loads(receipt_bytes)
    if receipt.get("ready") is not True:
        raise RuntimeError("Receipt exists but does not declare ready=true")
    source = Path(receipt["artifacts_path"])
    if not source.is_absolute():
        raise RuntimeError("Receipt artifacts_path must be absolute")
    content = source.read_bytes()
    actual = hashlib.sha256(content).hexdigest()
    if actual != receipt["artifacts_sha256"]:
        raise RuntimeError("Ready receipt does not match the exact artifacts file")
    frozen = EXEC / "artifacts.json"
    if frozen.exists() and frozen.read_bytes() != content:
        raise RuntimeError("Artifacts changed after execution began")
    frozen.write_bytes(content)
    (EXEC / "artifacts-ready.json").write_bytes(receipt_bytes)
    return frozen, json.loads(content)


def worker(job):
    directory = EXEC / job["name"]
    directory.mkdir(exist_ok=True)
    with (directory / "worker.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (directory / "result.json").exists():
            return
        run = Path(job["repo"]) / "runs" / job["name"]
        state = {"state": "running", "pid": os.getpid(), "started_at": now(),
                 "run_id": job["name"], "argv": job["argv"], "run_directory": str(run)}
        save(directory / "state.json", state)
        if (run / "run.complete").exists():
            result = {"exit_code": int((run / "run.complete").read_text()),
                      "recovered_from": str(run / "run.complete")}
        elif run.exists():
            raise RuntimeError(f"Incomplete existing run needs investigation before resuming: {run}")
        else:
            result = command(job["argv"], directory, "run")
        state.update(state="auditing", run_exit=result["exit_code"], run_finished_at=now())
        save(directory / "state.json", state)
        evidence = run / "evidence.json"
        summary = {
            "run_id": job["name"], "run_directory": str(run), "run_exit": result["exit_code"],
            "artifacts_sha256": digest(EXEC / "artifacts.json"),
            "verdict": None, "evidence_sha256": None, "audits": {},
        }
        prefix = [str(BRTEST), "--repo", job["repo"]]
        if evidence.exists():
            recorded = json.loads(evidence.read_text())
            summary.update(
                evidence_sha256=digest(evidence),
                verdict=recorded["run"]["result"]["verdict"],
                reasons=recorded["run"]["result"].get("reasons", []),
                target=recorded["run"]["target"],
                not_proven=recorded["run"].get("not_proven", []),
                env_failures=recorded["run"].get("env_failures", []),
                resource_changes=recorded["run"].get("resources", {}),
            )
            save(directory / "result-before-audits.json", summary)
            for name, args in [("validate", ["validate", str(evidence)]),
                               ("judge-verify", ["judge", "--verify", str(evidence)])]:
                summary["audits"][name] = command(prefix + args, directory, name, 60)
        for name, verb in [("residue-before", "residue"), ("cleanup", "cleanup"),
                           ("residue-after", "residue")]:
            args = [verb, "--run-id", job["name"], "--region", REGION]
            if verb == "cleanup":
                args += ["--runs-dir", str(Path(job["repo"]) / "runs")]
            summary["audits"][name] = command(prefix + args, directory, name)
        if evidence.exists() and digest(evidence) != summary["evidence_sha256"]:
            raise RuntimeError("Recorded evidence changed during the independent audit")
        summary["finished_at"] = now()
        save(directory / "result.json", summary)
        state.update(state="complete", verdict=summary["verdict"], finished_at=now())
        save(directory / "state.json", state)


def alive(pid, token):
    try:
        return token.encode() in Path(f"/proc/{pid}/cmdline").read_bytes()
    except FileNotFoundError:
        return False


def drive(attempt):
    EXEC.mkdir(exist_ok=True)
    with (EXEC / "driver.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        frozen, artifacts = frozen_inputs()
        matrix_path = EXEC / "matrix.json"
        if not matrix_path.exists():
            build_path = ROOT / "construct-build" / "receipt.json"
            build = json.loads(build_path.read_text())
            if (build["exit_code"] != 0 or build["status_before"] or build["status_after"]
                    or build["source_head"] != build["source_head_after"]
                    or build["binary_after_sha256"] != digest(BRTEST)):
                raise RuntimeError("Construct build receipt does not prove the selected binary")
            prepared = command([sys.executable, str(ROOT / "prepare-matrix.py"), str(frozen),
                                "--attempt", str(attempt)],
                               EXEC, "prepare-matrix", 60)
            if prepared["exit_code"] != 0:
                raise RuntimeError("Matrix preparation failed")
            matrix = json.loads((ROOT / "matrix.json").read_text())
            matrix_path.write_text(json.dumps(matrix, indent=2) + "\n")
            mapping = {}
            for job in matrix["jobs"]:
                ami = job["argv"][job["argv"].index("--ami") + 1]
                image = next(item for item in artifacts["images"].values() if item["ami"] == ami)
                test = job["argv"][job["argv"].index("run") + 1]
                mapping[job["name"]] = {
                    "image": image, "test_definition_sha256":
                    digest(Path(job["repo"]) / "tests" / test / "test.toml"),
                }
            save(EXEC / "tested-artifact-mapping.json", {
                "artifacts_sha256": digest(frozen), "matrix_sha256": digest(matrix_path),
                "construct_binary": str(BRTEST), "construct_binary_sha256": digest(BRTEST),
                "construct_build_receipt": str(build_path), "construct_build_receipt_sha256": digest(build_path),
                "construct_source_head": build["source_head"], "construct_source_tree": build["source_tree"],
                "lanes": mapping,
            })
        matrix = json.loads(matrix_path.read_text())
        mapping = json.loads((EXEC / "tested-artifact-mapping.json").read_text())
        if digest(BRTEST) != mapping["construct_binary_sha256"]:
            raise RuntimeError("Construct binary changed since matrix preparation")
        if digest(matrix_path) != mapping["matrix_sha256"] or digest(frozen) != mapping["artifacts_sha256"]:
            raise RuntimeError("Frozen matrix or artifacts changed since preparation")
        for job in matrix["jobs"]:
            test = job["argv"][job["argv"].index("run") + 1]
            definition = Path(job["repo"]) / "tests" / test / "test.toml"
            if digest(definition) != mapping["lanes"][job["name"]]["test_definition_sha256"]:
                raise RuntimeError(f"Test definition changed for {job['name']}")
        if not (EXEC / "launched.json").exists():
            prelaunch(artifacts)
            save(EXEC / "launched.json", {"started_at": now(), "jobs": len(matrix["jobs"])})
        children = {}
        handles = []
        for job in matrix["jobs"]:
            directory = EXEC / job["name"]
            directory.mkdir(exist_ok=True)
            if (directory / "result.json").exists():
                continue
            state_path = directory / "state.json"
            if state_path.exists():
                state = json.loads(state_path.read_text())
                if alive(state["pid"], job["name"]):
                    continue
            handle = (directory / "worker.log").open("ab")
            handles.append(handle)
            child = subprocess.Popen(
                [sys.executable, str(Path(__file__).resolve()), "--worker", job["name"]],
                stdout=handle, stderr=subprocess.STDOUT, env=ENV, start_new_session=True)
            children[job["name"]] = child
        print(f"{now()} launched/reattached {len(matrix['jobs'])} independent lanes", flush=True)
        reported = {}
        while True:
            statuses = {}
            for job in matrix["jobs"]:
                directory = EXEC / job["name"]
                result_path = directory / "result.json"
                state_path = directory / "state.json"
                if result_path.exists():
                    result = json.loads(result_path.read_text())
                    state = {"state": "complete", "verdict": result["verdict"], "run_exit": result["run_exit"],
                             "audit_exits": {name: audit["exit_code"] for name, audit in result["audits"].items()}}
                elif state_path.exists():
                    state = json.loads(state_path.read_text())
                    before_audits = directory / "result-before-audits.json"
                    if before_audits.exists():
                        result = json.loads(before_audits.read_text())
                        state.update(verdict=result["verdict"], reasons=result.get("reasons", []))
                    child = children.get(job["name"])
                    if (child and child.poll() is not None) or not alive(state["pid"], job["name"]):
                        state.update(state="worker-failed", worker_exit=child.returncode if child else None)
                else:
                    child = children.get(job["name"])
                    state = {"state": "starting" if child and child.poll() is None else "worker-failed"}
                statuses[job["name"]] = state
                signature = (state["state"], state.get("verdict"), state.get("run_exit"))
                if reported.get(job["name"]) != signature:
                    print(f"{now()} {job['name']}: {signature}", flush=True)
                    reported[job["name"]] = signature
            finished = all(item["state"] in ("complete", "worker-failed") for item in statuses.values())
            save(EXEC / "status.json", {"state": "complete" if finished else "running",
                                       "updated_at": now(), "jobs": statuses})
            if finished:
                for handle in handles:
                    handle.close()
                return
            time.sleep(5)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker")
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    if args.status:
        print((EXEC / "status.json").read_text() if (EXEC / "status.json").exists() else "Not started")
    elif args.worker:
        jobs = json.loads((EXEC / "matrix.json").read_text())["jobs"]
        worker(next(job for job in jobs if job["name"] == args.worker))
    else:
        drive(args.attempt)


if __name__ == "__main__":
    main()
