import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "run.json").read_text())
evidence_commit = sys.argv[1]
assert len(evidence_commit) == 40 and all(char in "0123456789abcdef" for char in evidence_commit)
base = f"https://github.com/piyush-awslab/bottlerocket-core-kit/blob/{evidence_commit}/host-package-updates-20261215"
notes = json.loads((ROOT / "testing-notes.json").read_text())
snippets = json.loads((ROOT / "evidence/report-snippets.json").read_text())
complete = json.loads((ROOT / "evidence/runtime-complete.json").read_text())
assert complete["passed"] == 15 and complete["partial"] == 1
old = json.loads((ROOT / "evidence/preflight/pr.stdout").read_text())
current = json.loads(subprocess.check_output([
    "gh", "pr", "view", "12", "--repo", "piyush-awslab/bottlerocket-core-kit",
    "--json", "body,headRefOid,headRefName,url",
], text=True))
assert current["body"] == old["body"], "The PR description changed; preserve those edits before proceeding."
historical = old["body"].split("**kubernetes-1.32,", 1)[1].split("**Terms of contribution:**", 1)[0]
historical = "**kubernetes-1.32," + historical
sections = []
for package, note in notes.items():
    data = snippets[package]
    links = ", ".join(
        f"[{item['check']}]({base}/{data['native']}/{item['path']})" for item in data["sources"])
    links += f", [run result]({base}/{data['runlog']})"
    version = CONFIG["packages"][package]
    sections.append(
        f"### {package} {version}: {data['run']['verdict']}\n\n"
        f"{note['purpose']} {note['test']}\n\n"
        f"{note['proves']} Both x86_64 and ARM package builds passed; this runtime test used x86_64.\n\n"
        f"Selected actual output from {links}:\n\n"
        "```text\n" + "\n".join(data["lines"]) + "\n```\n"
    )
body = f"""**Issue number:**

N/A. Routine package updates.

**Description of changes:**

Update Kubernetes 1.32–1.37 EKS-D releases, ECR credential providers 1.32–1.37,
aws-signing-helper to 1.8.7, aws-iam-authenticator to 0.7.25, and the twelve
system/AWS packages listed in the new testing sections below. Refresh their
source URLs and SHA-512 hashes. Select Go 1.27 for aws-signing-helper to meet
its upstream requirement.

Kubernetes patch versions stay unchanged; these are EKS-D release updates.
The synchronized base already contained aws-iam-authenticator 0.7.24.
Readline already had patches 001–006 on 8.3, and aws-otel-collector was already
0.51.0. Both requested targets were built and tested without empty update commits.

nvme-cli 3.3 now includes its integrated libnvme3 shared library and built-in
plugins. The package omits optional services and drops the old external libnvme
dependency. Refresh the libtss2 release key and iproute signing subkey.
Exclude rdma-core's new Broadcom library consistently with the existing
EFA-only provider selection.

The PR contains 26 unsigned commits with DCO sign-off.
[Current source/build/runtime evidence]({base}/README.md).

**Testing done:**

### How these tests work

Bottlerocket is the operating system beneath the containers. The adjacent
`../bottlerocket-construct` project supplies a program named `brtest`.
An Amazon Machine Image (AMI) contains the OS used to start an EC2 virtual
machine. `brtest` starts temporary machines from our newly built images,
runs commands against the host OS, records their output and exit codes,
checks the expected results and removes the test resources.
Sixteen independent tests started in parallel, each on its own machine.
A separate NVMe retry used a seventeenth machine.

For this addition, all fourteen targets built successfully for both x86_64 and
ARM, the two supported processor families. The complete x86_64 core kit
(the bundle of OS packages) and four test AMIs also built successfully.
The images reuse the retained host-ctr kernel-kit containing the Linux kernel
and drivers. Its file fingerprint is unchanged. Runtime testing used x86_64.
File hashes, or fingerprints, on the running hosts matched the files extracted
from the built packages.

Fifteen runs passed. The RDMA run is **PARTIAL**, solely because no shipped tool
can test RDMA data transfer. Its device and active-port checks passed.
A separate XFS striped-storage integration test and a Kubernetes 1.37
node-join/private-ECR-pull test passed. Full Kubernetes conformance was not rerun
for this addition; the earlier conformance results below identify their original
test dates and images.

Some passing checks intentionally expect a nonzero command exit code.
Invalid configuration must be rejected, and tracing must preserve a child
program's failure code. A ten-second timeout deliberately stops the healthy
collector process. The checks compare these results with their stated expectations.

The crash-dump test uses a custom aws-dev image with reserved crash memory and
unencrypted test storage. That image also includes the collector and a real
libffi consumer for their tests. These image settings are temporary testing
inputs and are not part of this PR.

Nine standalone Kubernetes-image tests initially had an unsuitable ECS
instance profile. Their boot logs identified a missing EC2 lookup permission.
Before any checks ran, those temporary machines were switched to the existing
EKS node profile and rebooted. No shared IAM policies changed.
[Setup correction and API receipts]({base}/evidence/profile-recovery/complete.json).

The first NVMe attempt failed because the deprecated `id-ctrl` command emits
a warning and Construct combines stderr with stdout before parsing JSON.
The retry uses the current `nvme id ctrl`/`nvme id ns` commands with unchanged
model and capacity expectations. It also verifies Bottlerocket's device-name
helper still parses the legacy binary output.
[Original failed attempt]({base}/construct/execution/host-20261215-nvme-cli/result.json) ·
[Retry command and definition]({base}/construct/execution/retry-matrix.json).

[28 package build receipts]({base}/evidence/package-builds-final.json) ·
[Package and binary identities]({base}/evidence/package-identities.json) ·
[Actual test commands]({base}/construct/execution/matrix.json) ·
[Independent result/hash/cleanup audit]({base}/evidence/runtime-audit.json)

{chr(10).join(sections)}

### Cleanup and test scope

The saved results passed Construct's evidence-format checks. Recomputing
the pass/fail decisions from saved output produced the same results, and
every referenced output file matched its recorded fingerprint.
All test instances were terminated, the four AMIs and their snapshots were
removed, and the run-owned registry was removed. The warm EKS/ECS clusters and
baseline EKS access were preserved. Temporary build settings and the ARM
checkout's original source were restored.
[Cleanup receipts]({base}/evidence/cleanup/complete.json) and
[full plain-English testing report]({base}/README.md).

### Earlier Kubernetes and AWS credential testing

The original fourteen packages built on x86_64 and ARM. The excerpts below
retain their earlier provenance. Conformance ran on the December 14 AMIs.
The added ECR 1.32/1.33 providers ran on rebuilt December 15 AMIs before this
system-package extension. These earlier results are not conformance results
for the newly built images above.

{historical.strip()}

**Terms of contribution:**

By submitting this pull request, I agree that this contribution is dual-licensed under the terms of both the Apache License, version 2.0, and the MIT license.
"""
assert len(body) < 65000, len(body)
(ROOT / "pr-body.md").write_text(body)
(ROOT / "evidence/pr-prepared.json").write_text(json.dumps({
    "evidence_commit": evidence_commit, "source_commit": complete["source_commit"],
    "body_characters": len(body), "prior_body_verified_unchanged": True,
    "title": "packages: update Kubernetes, AWS and system tools",
}, indent=2) + "\n")
print(f"Prepared {len(body)} characters of package-specific testing documentation.")
