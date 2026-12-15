import concurrent.futures
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence/profile-recovery"
OUT.mkdir(exist_ok=True)
PROFILE = "eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5"
matrix = json.loads((ROOT / "construct/execution/matrix.json").read_text())
jobs = [job for job in matrix["jobs"]
        if job["variant"] == "aws-k8s-1.37" and job["test"] != "kubernetes"]
assert len(jobs) == 9


def aws(label, *args):
    argv = ["aws", "--region", "us-west-2", "--output", "json", *args]
    result = subprocess.run(argv, capture_output=True, text=True)
    (OUT / (label + ".json")).write_text(json.dumps({
        "argv": argv, "at": datetime.now(timezone.utc).isoformat(),
        "exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr,
    }, indent=2) + "\n")
    result.check_returncode()
    return json.loads(result.stdout) if result.stdout.strip() else {}


assert aws("caller", "sts", "get-caller-identity")["Account"] == "858688938258"
profile = aws("profile", "iam", "get-instance-profile",
              "--instance-profile-name", PROFILE)["InstanceProfile"]
assert profile["Roles"][0]["RoleName"] == "construct-eks-1-37-NodeRole-rBLKNtTpuCyQ"


def recover(job):
    name = job["name"]
    directory = Path(job["repo"]) / "runs" / name
    assert not (directory / "evidence.json").exists()
    assert not list((directory / "artifacts").glob("C*.stdout"))
    found = aws(name + "-before", "ec2", "describe-instances", "--filters",
                "Name=tag:play-run,Values=" + name,
                "Name=instance-state-name,Values=running")["Reservations"]
    instance, = [item for reservation in found for item in reservation["Instances"]]
    assert instance["ImageId"] == "ami-0393748551873fc42"
    assert instance["IamInstanceProfile"]["Arn"].endswith("/construct-ecs-node")
    instance_id = instance["InstanceId"]
    association, = aws(name + "-association", "ec2", "describe-iam-instance-profile-associations",
                       "--filters", "Name=instance-id,Values=" + instance_id)["IamInstanceProfileAssociations"]
    assert association["State"] == "associated"
    changed = aws(name + "-replace", "ec2", "replace-iam-instance-profile-association",
                  "--association-id", association["AssociationId"],
                  "--iam-instance-profile", "Name=" + PROFILE)["IamInstanceProfileAssociation"]
    assert changed["IamInstanceProfile"]["Arn"] == profile["Arn"]
    aws(name + "-reboot", "ec2", "reboot-instances", "--instance-ids", instance_id)
    return {"run_id": name, "instance_id": instance_id, "old_profile": "construct-ecs-node",
            "new_profile": PROFILE, "reboot_requested": True, "checks_started_before_recovery": False}


with concurrent.futures.ThreadPoolExecutor(max_workers=9) as pool:
    results = list(pool.map(recover, jobs))
(OUT / "complete.json").write_text(json.dumps({
    "reason": "The ECS profile lacks ec2:DescribeInstances required by Kubernetes variant startup.",
    "recovery": "Switched only these nine test instances to the existing EKS node profile and rebooted before any checks ran.",
    "shared_iam_policies_changed": False,
    "instances": results,
}, indent=2) + "\n")
print(json.dumps(results, indent=2))
