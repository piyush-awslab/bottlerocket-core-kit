from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "run.json").read_text())
PRIOR = Path(CONFIG["prior_run"])
OUT = ROOT / "evidence/cleanup"
OUT.mkdir(exist_ok=True)


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + "\n")


def aws(label, *args):
    argv = ["aws", "--region", CONFIG["region"], "--output", "json", *args]
    result = subprocess.run(argv, capture_output=True, text=True)
    save(label + ".json", {"argv": argv, "exit_code": result.returncode,
                          "stdout": result.stdout, "stderr": result.stderr})
    result.check_returncode()
    return json.loads(result.stdout) if result.stdout.strip() else {}


complete = json.loads((ROOT / "evidence/runtime-complete.json").read_text())
assert complete["passed"] == 15 and complete["partial"] == 1 and complete["cleanup_verified"]
builds = json.loads((ROOT / "evidence/package-builds-final.json").read_text())
assert len(builds) == 28 and all(row["exit_code"] == 0 for row in builds)
assert aws("caller", "sts", "get-caller-identity")["Account"] == CONFIG["account"]
runs = json.loads((ROOT / "evidence/runtime-attempts-audit.json").read_text())
assert len(runs) == 17
instance_ids = sorted({run["instance_id"] for run in runs})
instances = aws("instances", "ec2", "describe-instances", "--instance-ids", *instance_ids)
found = [instance for reservation in instances["Reservations"] for instance in reservation["Instances"]]
assert {instance["InstanceId"] for instance in found} == set(instance_ids)
assert all(instance["State"]["Name"] == "terminated" for instance in found)
tag_filter = "Name=tag:play-run,Values=" + ",".join(run["run_id"] for run in runs)
for label, verb, key in [
    ("volumes", "describe-volumes", "Volumes"), ("interfaces", "describe-network-interfaces", "NetworkInterfaces"),
    ("security-groups", "describe-security-groups", "SecurityGroups"), ("vpcs", "describe-vpcs", "Vpcs"),
]:
    assert not aws(label, "ec2", verb, "--filters", tag_filter)[key]
cluster = aws("eks", "eks", "describe-cluster", "--name", "construct-warm-1-37")["cluster"]
assert cluster["version"] == "1.37" and cluster["status"] == "ACTIVE"
entries = aws("access", "eks", "list-access-entries", "--cluster-name", cluster["name"])["accessEntries"]
baseline = json.loads((ROOT / "evidence/preflight/access.stdout").read_text())["accessEntries"]
assert set(entries) == set(baseline)
ecs = aws("ecs", "ecs", "describe-clusters", "--clusters", "construct-ecs-warm")["clusters"]
before_ecs = json.loads((ROOT / "evidence/preflight/ecs.stdout").read_text())["clusters"]
assert len(ecs) == 1 and ecs[0]["clusterArn"] == before_ecs[0]["clusterArn"] and ecs[0]["status"] == "ACTIVE"
artifacts = json.loads((ROOT / "artifacts.json").read_text())
expected = {item["ami"]: item["aws_image"] for item in artifacts["images"].values()}
assert len(expected) == 4
image_filter = "Name=image-id,Values=" + ",".join(expected)
live = aws("images-before", "ec2", "describe-images", "--owners", "self", "--filters", image_filter)["Images"]
for image in live:
    original = expected[image["ImageId"]]
    assert image["OwnerId"] == CONFIG["account"] and not image["Public"]
    assert image["Name"] == original["Name"] and image["BlockDeviceMappings"] == original["BlockDeviceMappings"]
in_use = aws("image-instances", "ec2", "describe-instances", "--filters", image_filter,
             "Name=instance-state-name,Values=pending,running,stopping,stopped,shutting-down")
assert not any(item["Instances"] for item in in_use["Reservations"])
snapshots = sorted({mapping["Ebs"]["SnapshotId"] for image in expected.values()
                    for mapping in image["BlockDeviceMappings"] if "SnapshotId" in mapping.get("Ebs", {})})
actual_snapshots = aws("snapshots-before", "ec2", "describe-snapshots", "--owner-ids", CONFIG["account"],
                       "--filters", "Name=snapshot-id,Values=" + ",".join(snapshots))["Snapshots"]
assert all(snapshot["OwnerId"] == CONFIG["account"] for snapshot in actual_snapshots)
for snapshot in actual_snapshots:
    references = aws("snapshot-references-" + snapshot["SnapshotId"], "ec2", "describe-images",
                     "--owners", "self", "--filters",
                     "Name=block-device-mapping.snapshot-id,Values=" + snapshot["SnapshotId"])["Images"]
    assert {image["ImageId"] for image in references} <= expected.keys()
for image in live:
    aws("deregister-" + image["ImageId"], "ec2", "deregister-image", "--image-id", image["ImageId"])
for snapshot in actual_snapshots:
    snapshot_id = snapshot["SnapshotId"]
    for attempt in range(10):
        try:
            aws(f"delete-{snapshot_id}-{attempt}", "ec2", "delete-snapshot", "--snapshot-id", snapshot_id)
            break
        except subprocess.CalledProcessError:
            if attempt == 9:
                raise
            time.sleep(3)
assert not aws("images-after", "ec2", "describe-images", "--owners", "self", "--filters", image_filter)["Images"]
assert not aws("snapshots-after", "ec2", "describe-snapshots", "--owner-ids", CONFIG["account"],
               "--filters", "Name=snapshot-id,Values=" + ",".join(snapshots))["Snapshots"]
save("cloud-complete.json", {"instances_terminated": instance_ids, "amis_deleted": sorted(expected),
                             "snapshots_deleted": snapshots, "warm_clusters_preserved": ["construct-warm-1-37", "construct-ecs-warm"],
                             "tagged_resources_remaining": 0, "baseline_access_preserved": True})
registry = json.loads((ROOT / "evidence/registry.json").read_text())
archive = ROOT / "evidence/test-configuration"
variants = [ROOT / "variants" / variant for variant in artifacts["images"]]
for checkout in [Path(CONFIG["product"]), PRIOR / "kernel-artifact"] + variants:
    for name in ["Twoliter.toml", "Twoliter.lock", "Twoliter.override", "Infra.toml"]:
        path = checkout / name
        if path.exists():
            destination = archive / checkout.name / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, destination)
    infra = checkout / "Infra.toml"
    if infra.exists():
        if checkout in variants:
            assert infra.read_text() == '[aws]\nregions = ["us-west-2"]\n'
        else:
            assert registry["registry"] in infra.read_text()
        infra.unlink()
for checkout in variants:
    if (checkout / "Twoliter.override").exists():
        assert registry["registry"] in (checkout / "Twoliter.override").read_text()
        (checkout / "Twoliter.override").unlink()
    for relative in ["Twoliter.toml", "Twoliter.lock", "variants/aws-dev/Cargo.toml", "Cargo.lock"]:
        original = ROOT / "evidence/configuration" / checkout.name / relative
        current = checkout / relative
        if current.exists():
            dest = archive / checkout.name / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(current, dest)
        if original.exists():
            shutil.copyfile(original, current)
        elif relative == "Twoliter.lock":
            current.unlink(missing_ok=True)
for original in (ROOT / "evidence/arm-original").rglob("*"):
    if original.is_file():
        target = Path(CONFIG["arm"]) / original.relative_to(ROOT / "evidence/arm-original")
        shutil.copyfile(original, target)
        assert original.read_bytes() == target.read_bytes()
(Path(CONFIG["arm"]) / "packages/libtss2/gpgkey-7A8F470DA9C8B2CACED1DBAAF1B152D9441A2563.asc").unlink(missing_ok=True)
for checkout in [Path(CONFIG["product"])] + variants:
    assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=checkout, text=True), checkout
containers = set(subprocess.check_output(["docker", "ps", "-aq", "--no-trunc"], text=True).splitlines())
if registry["id"] in containers:
    info, = json.loads(subprocess.check_output(["docker", "inspect", registry["id"]], text=True))
    assert info["Name"] == "/" + registry["name"]
    assert info["Config"]["Labels"]["bottlerocket-test"] == "host-package-updates-20261215"
    subprocess.run(["docker", "rm", "-f", registry["id"]], check=True, capture_output=True)
volumes = set(subprocess.check_output(["docker", "volume", "ls", "-q"], text=True).splitlines())
if registry["volume"] in volumes:
    subprocess.run(["docker", "volume", "rm", registry["volume"]], check=True, capture_output=True)
save("complete.json", {"finished_at": datetime.now(timezone.utc).isoformat(),
                       "cloud_cleanup_passed": True, "configuration_restored": True,
                       "arm_original_source_restored": True, "local_registry_removed": registry["id"],
                       "product_worktree_clean": True})
print("Cloud and local cleanup verified.")
