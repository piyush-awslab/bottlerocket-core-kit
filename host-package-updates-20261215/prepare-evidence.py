import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "run.json").read_text())
GITHUB = Path(CONFIG["prior_run"]) / "github-evidence"
SUBDIR = "host-package-updates-20261215"
OUT = GITHUB / SUBDIR


def read(relative):
    return json.loads((ROOT / relative).read_text())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def excerpt(package, evidence):
    choices = {
        "ethtool": [("driver-info", r"^driver:"), ("version", r".")],
        "iproute": [("version", r"."), ("qdisc", r"^qdisc")],
        "kmod": [("modinfo-name", r"."), ("version", r"^kmod version")],
        "makedumpfile": [("makedumpfile-version", r"^makedumpfile:"),
                         ("vmcore-size", r"."), ("vmcore-header", r".")],
        "nvme-cli": [("version", r"."), ("id-ns", r"^nsze"), ("ghostdog-device-name", r"^XVD_DEVICE_NAME=")],
        "strace": [("version", r"^strace"), ("trace-file", r"execve")],
        "xfsprogs": [("version", r"^mkfs\.xfs"), ("io-write", r"^wrote "),
                     ("repair-check", r"^No modify flag set, skipping filesystem flush")],
        "libtss2": [("getcap", r"TPM2_PT_MANUFACTURER")],
        "readline": [("interactive-add", r"^nft> add"), ("interactive-delete", r"^nft> delete")],
        "libffi": [("bind", r"virtual machine")],
        "libinih": [("mkfs-good-config", r"^Parameters parsed.*work/good\.conf"),
                    ("mkfs-bad-config", r"Unrecognised")],
        "rdma-core": [("devinfo", r"vendor_id:|state:")],
        "ecs-agent": [("ecs-exec", r"^brtest-exec-")],
        "aws-otel-collector": [("run", r"Everything is ready"), ("rejects", r'unknown type: "brtestnone"')],
    }
    checks = {check["plan_item"]: check for check in evidence["checks"]}
    lines, sources = [], []
    for name, pattern in choices[package]:
        check = checks[name]
        assert check["verdict"] == "PASS"
        chosen = [line for line in check["stdout"]["text"].splitlines() if re.search(pattern, line)]
        assert chosen, (package, name, check["stdout"]["text"])
        chosen = list(dict.fromkeys(chosen))
        if package == "libtss2":
            output = check["stdout"]["text"].splitlines()
            start = output.index(chosen[0])
            chosen = output[start:start + 2]
        lines.extend(chosen[:2])
        sources.append({"check": name, "command": check["command"], "exit_code": check["exit_code"],
                        "path": check["stdout"]["artifact"]["path"]})
    return lines, sources


if __name__ == "__main__":
    cleanup = read("evidence/cleanup/complete.json")
    assert cleanup["cloud_cleanup_passed"] and cleanup["configuration_restored"]
    assert read("evidence/runtime-complete.json")["passed"] == 15
    assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=GITHUB, text=True)
    runtime = read("evidence/runtime-audit.json")
    commits = read("evidence/commits.json")
    artifacts = read("artifacts.json")
    notes = read("testing-notes.json")
    head = artifacts["source_commit"]
    product = Path(CONFIG["product"])
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=product, text=True).strip() == head
    assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=product, text=True)
    for row in read("evidence/source/changed-files.json"):
        path = product / row["path"]
        assert (not path.exists()) if row.get("deleted") else digest(path) == row["sha256"]
    history = subprocess.check_output([
        "git", "log", "--format=%H%x09%G?%x09%s", "a86c2dc988f5c3c4ee6e4a264a3cf0918e8dd022..HEAD",
    ], cwd=product, text=True).splitlines()
    assert len(history) == 26 and all(line.split("\t")[1] == "N" for line in history)
    subprocess.run(["git", "diff", "--check", "a86c2dc988f5c3c4ee6e4a264a3cf0918e8dd022..HEAD"],
                   cwd=product, check=True)
    messages = subprocess.check_output([
        "git", "log", "--format=%B%x00", "a86c2dc988f5c3c4ee6e4a264a3cf0918e8dd022..HEAD",
    ], cwd=product, text=True).split("\0")
    assert all("Signed-off-by:" in message for message in messages if message.strip())
    (ROOT / "evidence/source/final-git-audit.json").write_text(json.dumps({
        "source_commit": head, "commits": history, "unsigned_commits": 26,
        "new_commits": 12, "product_clean": True, "tested_source_matches": True,
        "diff_check_passed": True, "all_commits_have_dco_signoff": True,
    }, indent=2) + "\n")
    selected = set()
    extensions = {".json", ".log", ".stdout", ".stderr", ".toml", ".lock", ".override", ".patch", ".txt"}
    for base in [ROOT / "evidence", ROOT / "construct/execution"]:
        for path in base.rglob("*"):
            if not path.is_file() or path.is_symlink() or path.suffix not in extensions:
                continue
            if "arm-original" in path.parts or "diagnostics" in path.parts or any("cache" in part for part in path.parts):
                continue
            if path.parent in {ROOT / "evidence/preflight", ROOT / "construct/execution/prelaunch"} and path.stem in {"instances", "profiles"}:
                continue
            if "packaged" in path.parts and path.name != "identity.json":
                continue
            selected.add(path)
    for path in ROOT.glob("*.py"):
        selected.add(path)
    selected.update([ROOT / "run.json", ROOT / "artifacts.json", ROOT / "testing-notes.json",
                     ROOT / "construct/run-parallel.py"])
    selected.update((ROOT / "planning").glob("*.md"))
    native_count = 0
    for path in (ROOT / "construct/lanes").glob("*/runs/*/evidence.json"):
        selected.add(path)
        if path.with_name("testing-done.md").exists():
            selected.add(path.with_name("testing-done.md"))
        for artifact in json.loads(path.read_text())["artifacts"]:
            original = path.parent / artifact["path"]
            assert digest(original) == artifact["sha256"]
            selected.add(original)
            native_count += 1
    for matrix_name in ["matrix.json", "retry-matrix.json"]:
        for job in read("construct/execution/" + matrix_name)["jobs"]:
            selected.add(Path(job["repo"]) / "tests" / job["test"] / "test.toml")
    patterns = {
        "private-key": r"-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----",
        "aws-key": r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
        "github-token": r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b",
        "bearer": r"Bearer\s+[A-Za-z0-9_\-.]{30,}",
        "jwt": r"\beyJ[A-Za-z0-9_\-]+\.eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+",
        "eks-token": r"k8s-aws-v1\.[A-Za-z0-9_-]+",
        "aws-secret": r'(?i)(?:aws_secret_access_key|aws_session_token|SecretAccessKey|SessionToken)["\s]*[:=]\s*["\']?[A-Za-z0-9/+=]{30,}',
        "signed-url": r"(?i)[?&]X-Amz-Signature=[0-9a-f]{64}",
    }
    for path in selected:
        text = path.read_text()
        for label, pattern in patterns.items():
            assert not re.search(pattern, text), (path, label)
    sections, snippets, rows = [], {}, []
    for package, note in notes.items():
        run = next(item for item in runtime if package in item["packages"])
        native = Path(run["run_directory"])
        evidence = json.loads((native / "evidence.json").read_text())
        lines, sources = excerpt(package, evidence)
        runlog = ROOT / "construct/execution" / run["run_id"] / "run.stdout"
        verdict_lines = [line for line in runlog.read_text().splitlines()
                         if line.startswith("verdict:") or line.startswith("exit:")]
        assert len(verdict_lines) == 2
        lines += verdict_lines
        native_relative = native.relative_to(ROOT)
        links = [f"[{source['check']}]({native_relative}/{source['path']})" for source in sources]
        links.append(f"[run result]({runlog.relative_to(ROOT)})")
        snippet = "\n".join(lines)
        snippets[package] = {"run": run, "lines": lines, "sources": sources,
                             "native": str(native_relative), "runlog": str(runlog.relative_to(ROOT))}
        version = CONFIG["packages"][package]
        rows.append(f"| {package} | {version} | PASS / PASS | {run['verdict']} |")
        sections.append(
            f"## {package} {version}\n\n{note['purpose']}\n\n"
            f"{note['test']}\n\n{note['proves']}\n\n"
            f"Both architecture builds passed. Runtime result: **{run['verdict']}** on "
            f"`{run['variant']}`, instance `{run['instance_id']}`.\n\n"
            f"Selected unchanged lines from {', '.join(links)}:\n\n"
            f"```text\n{snippet}\n```\n\n"
            f"[All checks and expected exit codes]({native_relative}/testing-done.md) · "
            f"[Native evidence]({native_relative}/evidence.json)\n"
        )
    purposes = {
        "aws-k8s-1.37": "Network and storage tools; Kubernetes node and image-pull check",
        "aws-dev": "Crash capture, tracing, library consumer and collector startup",
        "aws-mantle-1": "TPM-backed security-library checks",
        "aws-ecs-4": "ECS registration and container tasks",
    }
    image_rows = "\n".join(f"| {variant} | {purposes[variant]} | `{item['ami']}` |"
                           for variant, item in artifacts["images"].items())
    report = f"""# System and AWS package testing

This extension to PR #12 updates twelve packages and validates two targets
already in the synchronized base. Readline already has upstream patches
001 through 006 on version 8.3; aws-otel-collector is already 0.51.0.
The source commit tested here is `{head}`. The twelve new commits are
unsigned and include DCO sign-off.

## What bottlerocket-construct does

Bottlerocket is the operating system under the containers. Its host tools
cannot be tested merely by installing them on an ordinary development laptop.
`bottlerocket-construct` is the adjacent test project used here. Its `brtest`
program starts temporary EC2 machines from our newly built Amazon Machine
Images, or AMIs. It runs the specified commands on those machines, records
their output and exit codes, evaluates the expectations, and removes the
test resources. Sixteen independent tests started in parallel, one per machine.
The NVMe test needed a separate retry on a seventeenth machine, as explained below.

A passing compile means the package can be built for that processor.
A passing runtime check means the stated operation worked on the running OS.
These results are separate. All fourteen targets built for x86_64 and aarch64.
Runtime testing used x86_64. This report does not claim ARM runtime coverage.

The runner was built from clean Construct commit
`4ed89947671803413b24ba98b0d4093cd5a6d849`.
Its [build receipt](evidence/preflight/construct.json) identifies the executable.
The [initial test matrix](construct/execution/matrix.json) and
[NVMe retry](construct/execution/retry-matrix.json) record the actual commands.
The [independent audit](evidence/runtime-audit.json) checks the recorded results,
file hashes, image identities and cleanup receipts.

## Results

| Package | Requested version | Builds, x86_64 / ARM | Runtime |
| --- | --- | --- | --- |
{chr(10).join(rows)}

The final results are fifteen PASS and one PARTIAL. The RDMA run is PARTIAL solely because it cannot
exercise RDMA data transfer with the tools Bottlerocket ships. Its device and
active-port checks passed. The sixteen runs include an additional striped
storage integration test and a Kubernetes node-join/private-image-pull test.
Their [full results](evidence/runtime-audit.json) are separate from the package
checks below. This new image was not subjected to full Kubernetes conformance.
Earlier conformance results remain evidence for the earlier dated images.

Some passing tests intentionally expect an error. Invalid INI and collector
configuration must be rejected. A traced failing command must keep its failure
code. The collector's valid pipeline runs until a ten-second timeout stops it,
so exit 124 is expected. Read the check's expectation before interpreting a
nonzero command exit code.

## Which images and files were tested

| Variant | Purpose | Test AMI |
| --- | --- | --- |
{image_rows}

The complete x86_64 core kit built and was published to a temporary local
registry. The retained host-ctr kernel-kit 9.8.2 was republished without a
rebuild; its [digest is unchanged](evidence/kernel-reuse.json).
The four image builds used SDK 0.84.0 through temporary test configuration.
The custom aws-dev image adds open-vm-tools for the libffi consumer test and
aws-otel-collector for its startup test. It disables encrypted storage so
the crash kernel can save a dump. These image customizations are test inputs
and are not part of the package PR.

[Package identities](evidence/package-identities.json) record RPM versions,
processor types, RPM hashes and host executable/library hashes. Image
inventories and resolved kit digests are in [variant evidence](evidence/variants).
Selected executables or libraries from every targeted package were compared
on the running machine with the bytes extracted from the built RPM.
The matching hashes identify the exact files that each test ran.

## Build verification and packaging fixes

The [28 package build receipts](evidence/package-builds-final.json) contain the
commands, architecture, timestamps and exit status. Original attempts and
retries are retained separately. Downloaded archives were checked against
the new SHA-512 values, and existing patches applied. Packages with upstream
signatures verified those signatures during their successful builds.

The build checks caught and resolved release-specific packaging changes.
libtss2 uses another listed upstream maintainer's signing key. iproute uses
a new signing subkey under its existing primary key. nvme-cli 3.3 integrates
libnvme3, so its package now ships that library, keeps plugins built into the
CLI and omits optional service files. rdma-core adds a Broadcom library;
it is excluded consistently with the existing EFA-only provider selection.
The [source delta](evidence/source/change.patch) and
[unsigned commit audit](evidence/source/final-git-audit.json) show the final change.

The extra ephemeral-storage test substitutes `xfs_spaceman -c info` for
`xfs_info`, which Bottlerocket excludes. Upstream's xfs_info script calls that
same packaged command for mounted filesystems. The stripe expectations remain
unchanged. The captured test definition records this adjustment.

Nine standalone Kubernetes-image machines initially used the ECS instance
profile. Boot logs showed that it lacked `ec2:DescribeInstances`, which the
image needs during startup. Before their checks began, those nine disposable
machines were switched to the existing EKS node profile and rebooted.
No shared IAM policy was changed. The [recovery record](evidence/profile-recovery/complete.json)
and its adjacent API receipts preserve the original setup and the correction;
the launch commands in the matrix retain their original arguments.

The first NVMe run failed its JSON check because the legacy `id-ctrl` alias
emits a deprecation warning. The release writes that warning to stderr;
Construct's `apiclient exec` transport merges stderr into stdout. The retry
uses `nvme id ctrl` and `nvme id ns`, keeping the same JSON/model and capacity
expectations. It also checks `ghostdog ebs-device-name`, Bottlerocket's real
consumer of the legacy binary-output command. That check verifies existing
device-name discovery still works. The [original failed result](construct/execution/host-20261215-nvme-cli/result.json),
[source investigation](evidence/nvme-command-investigation.json), and
[all seventeen attempt audits](evidence/runtime-attempts-audit.json) are retained.
No product change was needed for this test adaptation.

{chr(10).join(sections)}

## Cleanup and evidence integrity

The saved results passed Construct's evidence-format checks. Recomputing
the pass/fail decisions from saved output produced the same results, and
every referenced output file matched its recorded fingerprint.
Construct's commands to find leftover resources, clean them up and check
again succeeded for every attempt.

The independent [cloud cleanup audit](evidence/cleanup/cloud-complete.json)
verified terminated test instances, no remaining run-tagged network or storage
resources, preservation of the warm EKS and ECS clusters, and unchanged baseline
EKS access. The four test AMIs and their snapshots were deleted after testing.
The [local cleanup receipt](evidence/cleanup/complete.json) confirms restoration
of temporary configurations and the ARM checkout's original source bytes,
and removal of the run-owned registry.

This directory contains byte-for-byte copies of selected original receipts.
The [export manifest](export-manifest.json) records their hashes.
All {native_count} referenced native artifacts were verified before publication.
Credentials, kubeconfigs, binaries, RPMs and disk images are excluded.
The AMI IDs above are historical test identities, not retained launch targets.
Absolute paths in receipts record the execution context.

The repository-root checksum file covers previous and new evidence:

```sh
sha256sum -c SHA256SUMS
```
"""
    (ROOT / "report.md").write_text(report)
    (ROOT / "evidence/report-snippets.json").write_text(json.dumps(snippets, indent=2) + "\n")
    OUT.mkdir(exist_ok=False)
    manifest = []
    for path in sorted(selected):
        relative = path.relative_to(ROOT)
        destination = OUT / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, destination)
        assert digest(destination) == digest(path)
        manifest.append({"path": str(relative), "bytes": path.stat().st_size, "sha256": digest(path)})
    (OUT / "README.md").write_text(report)
    (OUT / "export-manifest.json").write_text(json.dumps({
        "source_commit": head, "files": manifest, "copied_byte_for_byte": True,
        "native_artifact_hashes_verified": native_count,
    }, indent=2) + "\n")
    original = (GITHUB / "README.md").read_text()
    note = (
        f"The December 15 system and AWS package extension has "
        f"[package-by-package explanations and actual logs]({SUBDIR}/README.md). "
        "Earlier results below retain their original source and image identities.\n\n"
    )
    (GITHUB / "README.md").write_text(original.replace(
        "# Package update test evidence\n\n", "# Package update test evidence\n\n" + note, 1))
    sums = []
    for path in sorted(GITHUB.rglob("*")):
        if path.is_file() and ".git" not in path.parts and path != GITHUB / "SHA256SUMS":
            sums.append(f"{digest(path)}  {path.relative_to(GITHUB)}")
    (GITHUB / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    subprocess.run(["sha256sum", "--quiet", "-c", "SHA256SUMS"], cwd=GITHUB, check=True)
    for link in re.findall(r"\]\(([^)]+)\)", report):
        if "://" not in link:
            assert (OUT / link.split("#")[0]).exists(), link
    record = {"source_commit": head, "exported_receipts": len(manifest),
              "native_artifact_hashes_verified": native_count,
              "evidence_directory": str(OUT), "all_checksums_passed": True}
    (ROOT / "evidence/github-export.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))
