#!/usr/bin/env python3
"""Audit six completed warm-cluster tests using temporary, owned access."""

import concurrent.futures
import datetime
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import time
import sys
import urllib.parse

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence/supplemental-cleanup"
REGION = "us-west-2"
PRINCIPAL = "arn:aws:iam::858688938258:role/piyush-br-admin"
POLICY = "arn:aws:eks::aws:cluster-access-policy/AmazonEKSClusterAdminPolicy"
spec = importlib.util.spec_from_file_location("run_support", ROOT / "construct/run-parallel.py")
support = importlib.util.module_from_spec(spec)
spec.loader.exec_module(support)


def audit(minor):
    cluster = f"construct-warm-1-{minor}"
    run_id = f"retest-20261215-kubernetes-1-{minor}"
    audit_id = f"retest-20261215-1-{minor}-cleanup-audit"
    directory = OUT / f"1.{minor}"
    directory.mkdir(parents=True, exist_ok=False)
    counter = 0

    def call(label, argv, required=True):
        nonlocal counter
        counter += 1
        label = f"{counter:03d}-{label}"
        result = support.command(argv, directory, label, 60)
        stdout = (directory / f"{label}.stdout").read_text()
        stderr = (directory / f"{label}.stderr").read_text()
        if required and result["exit_code"] != 0:
            raise RuntimeError(f"{label}: {result['exit_code']}: {stderr}")
        return result["exit_code"], stdout, stderr

    def aws(label, *args, required=True):
        return call(label, ["aws", *args, "--region", REGION, "--output", "json"], required)

    def entry(label):
        code, stdout, stderr = aws(label, "eks", "describe-access-entry",
                                  "--cluster-name", cluster, "--principal-arn", PRINCIPAL, required=False)
        if code == 0:
            return json.loads(stdout)["accessEntry"]
        if "ResourceNotFoundException" in stderr:
            return None
        raise RuntimeError(f"Cannot establish access entry ownership: {stderr}")

    def ours(value):
        return value is not None and value.get("principalArn") == PRINCIPAL \
            and value.get("tags", {}).get("play-run") == audit_id

    result_path = directory / "result.json"
    result = {"run_id": run_id, "audit_id": audit_id, "cluster": cluster,
              "started_at": support.now(), "deleted_nodes": [], "access_entry_removed": False}
    run_result = json.loads((ROOT / "construct/execution" / run_id / "result.json").read_text())
    assert run_result["verdict"] == "PASS" and run_result["run_exit"] == 0
    evidence_path = Path(run_result["run_directory"]) / "evidence.json"
    evidence = json.loads(evidence_path.read_text())
    result["original_evidence_sha256"] = hashlib.sha256(evidence_path.read_bytes()).hexdigest()
    result["original_tool_audit_exits"] = {key: value["exit_code"] for key, value in run_result["audits"].items()}
    node = evidence["nodes"][0]
    instance_id, ami_id = node["instance_id"], node["ami_id"]
    result.update(instance_id=instance_id, ami_id=ami_id)
    _, stdout, _ = aws("instance-before", "ec2", "describe-instances", "--instance-ids", instance_id)
    instance = json.loads(stdout)["Reservations"][0]["Instances"][0]
    assert instance["State"]["Name"] == "terminated" and instance["ImageId"] == ami_id
    provider_id = f"aws:///{instance['Placement']['AvailabilityZone']}/{instance_id}"
    existing_entry = entry("entry-before")
    _, stdout, _ = aws("access-list-before", "eks", "list-access-entries", "--cluster-name", cluster)
    baseline_entries = json.loads(stdout)["accessEntries"]
    original_entries = json.loads((ROOT / f"evidence/preflight/access-1-{minor}.stdout").read_text())["accessEntries"]
    assert set(baseline_entries) == set(original_entries)
    reuse_access = PRINCIPAL in original_entries
    assert (existing_entry is not None) == reuse_access
    result["reused_baseline_access"] = reuse_access
    expires = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1)
    tags = {"Name": audit_id, "play-run": audit_id, "brtest": "1",
            "play-expires-at": expires.strftime("%Y-%m-%dT%H:%M:%SZ")}
    kubeconfig = directory / "kubeconfig"
    kubectl = [str(ROOT / "construct/tools" / f"kubectl-1.{minor}"), "--kubeconfig", str(kubeconfig),
               "--request-timeout=30s"]
    try:
        if not reuse_access:
            aws("create-entry", "eks", "create-access-entry", "--cluster-name", cluster,
                "--principal-arn", PRINCIPAL, "--type", "STANDARD", "--tags", json.dumps(tags),
                "--client-request-token", hashlib.sha256(audit_id.encode()).hexdigest())
            held = entry("created-entry")
            assert ours(held), "Created entry does not carry this audit's ownership tags."
            result["access_entry_arn"] = held["accessEntryArn"]
            aws("associate-policy", "eks", "associate-access-policy", "--cluster-name", cluster,
                "--principal-arn", PRINCIPAL, "--policy-arn", POLICY, "--access-scope", "type=cluster")
        aws("kubeconfig", "eks", "update-kubeconfig", "--name", cluster,
            "--kubeconfig", str(kubeconfig), "--alias", audit_id)
        kubeconfig.chmod(0o600)
        for attempt in range(12):
            code, stdout, stderr = call(f"nodes-before-{attempt}", kubectl + ["get", "nodes", "-o", "json"], False)
            if code == 0:
                nodes_before = json.loads(stdout)["items"]
                break
            time.sleep(5)
        else:
            raise RuntimeError(f"Temporary access did not become usable: {stderr}")
        result["nodes_before"] = [{"name": item["metadata"]["name"], "uid": item["metadata"]["uid"],
                                   "provider_id": item.get("spec", {}).get("providerID")}
                                  for item in nodes_before]
        for item in nodes_before:
            if item.get("spec", {}).get("providerID") != provider_id:
                continue
            metadata = item["metadata"]
            precondition = {
                "apiVersion": "v1", "kind": "DeleteOptions",
                "preconditions": {"uid": metadata["uid"], "resourceVersion": metadata["resourceVersion"]},
            }
            options = directory / f"delete-{metadata['name']}.json"
            support.save(options, precondition)
            call("delete-owned-node", kubectl + [
                "delete", "--raw", "/api/v1/nodes/" + urllib.parse.quote(metadata["name"], safe=""),
                "-f", str(options)])
            result["deleted_nodes"].append({"name": metadata["name"], "uid": metadata["uid"],
                                             "provider_id": provider_id, "instance_id": instance_id,
                                             "instance_state": "terminated", "ami_id": ami_id})
        _, stdout, _ = call("nodes-after", kubectl + ["get", "nodes", "-o", "json"])
        nodes_after = json.loads(stdout)["items"]
        assert all(item.get("spec", {}).get("providerID") != provider_id for item in nodes_after)
        result["owned_node_absent"] = True
        result["nodes_after"] = [{"name": item["metadata"]["name"], "uid": item["metadata"]["uid"],
                                  "provider_id": item.get("spec", {}).get("providerID")}
                                 for item in nodes_after]
        _, stdout, _ = call("namespaces-after", kubectl + [
            "get", "namespaces", "-l", f"play-run={run_id}", "-o", "json"])
        assert not json.loads(stdout)["items"], "A run-owned namespace remains."
        result["owned_namespaces_absent"] = True
        lane = ROOT / "construct/lanes" / f"kubernetes-1-{minor}"
        code, stdout, stderr = call("construct-residue-with-audit-access", [
            str(support.BRTEST), "--repo", str(lane), "residue", "--run-id", run_id, "--region", REGION], False)
        result["supplemental_residue_exit"] = code
        result["supplemental_residue_stdout"] = stdout
        assert code == 0, f"Supplemental residue check remains incomplete: {stdout} {stderr}"
    except Exception as error:
        result["error"] = str(error)
    finally:
        held = entry("entry-before-removal")
        if reuse_access:
            result["baseline_entry_unchanged"] = held == existing_entry
        elif ours(held):
            aws("delete-entry", "eks", "delete-access-entry", "--cluster-name", cluster,
                "--principal-arn", PRINCIPAL)
            for _ in range(12):
                if entry("entry-removal-readback") is None:
                    result["access_entry_removed"] = True
                    break
                time.sleep(2)
        elif held is None:
            result["access_entry_removed"] = True
        else:
            result["access_entry_ownership_changed"] = True
        _, stdout, _ = aws("access-list-after", "eks", "list-access-entries", "--cluster-name", cluster)
        final_entries = json.loads(stdout)["accessEntries"]
        result["baseline_entries_preserved"] = set(baseline_entries) == set(final_entries)
        result["caller_entry_absent"] = PRINCIPAL not in final_entries
        result["finished_at"] = support.now()
        access_restored = (result.get("baseline_entry_unchanged", False) if reuse_access
                           else result["access_entry_removed"] and result["caller_entry_absent"])
        result["success"] = not result.get("error") and access_restored and result["baseline_entries_preserved"]
        support.save(result_path, result)
    return result


OUT.mkdir(exist_ok=True)
lock = (OUT / "audit.lock").open("a")
fcntl.flock(lock, fcntl.LOCK_EX)
if (OUT / "summary.json").exists():
    assert json.loads((OUT / "summary.json").read_text())["all_success"]
    sys.exit(0)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    results = list(pool.map(audit, range(32, 38)))
support.save(OUT / "summary.json", {"clusters": results, "all_success": all(item["success"] for item in results)})
for result in results:
    print(result["cluster"], "PASS" if result["success"] else "INCOMPLETE", result.get("error", ""),
          "deleted_nodes", len(result["deleted_nodes"]), flush=True)
assert all(item["success"] for item in results)
