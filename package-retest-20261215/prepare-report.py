import hashlib
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "run.json").read_text())
GITHUB = Path(CONFIG["prior_run"]) / "github-evidence"
DEST = GITHUB / ROOT.name
NOTES = json.loads((Path(CONFIG["host_run"]) / "testing-notes.json").read_text())
CHOICES = {
    "ethtool": [("driver-info", r"^driver:"), ("version", r".")],
    "iproute": [("version", r"."), ("qdisc", r"^qdisc")],
    "kmod": [("modinfo-name", r"."), ("version", r"^kmod version")],
    "makedumpfile": [("makedumpfile-version", r"^makedumpfile:"),
                     ("vmcore-size", r"."), ("vmcore-header", r".")],
    "nvme-cli": [("version", r"."), ("id-ns", r"^nsze"),
                 ("ghostdog-device-name", r"^XVD_DEVICE_NAME=")],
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
    "aws-otel-collector": [("run", r"Everything is ready"),
                           ("rejects", r'unknown type: "brtestnone"')],
    "aws-signing-helper": [("signing-helper-version", r"."),
                           ("rsa-sha256-signature", r"^[0-9a-f]+$")],
}


def read(path):
    return json.loads((ROOT / path).read_text())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def proof(command, lines, context, source):
    assert lines
    return (f"{context}. [Original output]({source}).\n\n"
            f"```sh\n{command}\n```\n\n```text\n" + "\n".join(lines) + "\n```\n")


def package_section(package, version, jobs, runtime, include_runner=True):
    if package == "aws-signing-helper":
        job = next(j for j in jobs if j["test"] == "aws-signing-helper")
    else:
        job = next(j for j in jobs if package in j["packages"])
    result = next(r for r in runtime if r["run_id"] == job["name"])
    run = Path(result["run_directory"])
    evidence = json.loads((run / "evidence.json").read_text())
    checks = {c["plan_item"]: c for c in evidence["checks"]}
    if package.startswith("kubernetes-"):
        minor = package.removeprefix("kubernetes-")
        spec = Path(CONFIG["product"]) / "packages" / package / (package + ".spec")
        release, = re.findall(r"^%global releasever (\d+)$", spec.read_text(), re.M)
        version = f"{version} (EKS-D {release})"
        description = (
            "Kubernetes manages the containers on the node. Join the existing EKS "
            "cluster, verify the node becomes Ready with the expected kubelet "
            "version, and run a new private-ECR probe pod on that exact node. "
            "The node and pod identities and executable hashes are checked. "
            "**Conformance was skipped at the user's request.**")
        choices = [(f"kubelet-version-{minor.replace('.', '-')}", r"."), ("pod-log", r"^brtest-ok-")]
    elif package.startswith("ecr-credential-provider-"):
        description = (
            "The credential provider lets the node download container images from "
            "private Amazon ECR. Run a new probe pod with imagePullPolicy=Always "
            "and no imagePullSecrets, require successful completion on the tested "
            "node, and match the provider executable to the built RPM by SHA-256. "
            "The passing pull and marker exercise the configured provider.")
        choices = [("ecr-pull", r'"image":|"imagePullPolicy":|"phase":'),
                   ("pod-log", r"^brtest-ok-")]
    elif package == "aws-iam-authenticator":
        description = (
            "The authenticator participates in the AWS node authentication path. "
            "All six Kubernetes-minor tests require the new node to register and "
            "become Ready, then run a probe pod. Each checks the installed "
            "authenticator against the exact built executable. The excerpt below "
            "comes from the 1.32 run; all six results are linked in the matrix.")
        choices = [("aws-iam-authenticator-artifact-0", r"."), ("pod-log", r"^brtest-ok-")]
    elif package == "aws-signing-helper":
        description = (
            "The helper signs data using a certificate and key. Load a disposable "
            "RSA test key and certificate, sign the fixed test message with SHA-256, "
            "and compare the complete signature with the independent OpenSSL "
            "reference in the test fixture. This checks local signing, not an AWS "
            "Roles Anywhere credential exchange.")
        choices = CHOICES[package]
    else:
        note = NOTES[package]
        description = f"{note['purpose']} {note['test']}\n\n{note['proves']}"
        if package == "readline":
            description = description.replace(
                "Fresh upstream hashes and the patched source patchlevel of 6 prove the requested patch level.",
                "The unchanged package definition applies upstream patches 001–006.")
        choices = CHOICES[package]
    sections = [f"### {package} {version}: {result['verdict']}\n\n{description}\n\n"
                "Build checks: x86_64 and ARM PASS. Runtime: x86_64.\n"]
    for plan_item, pattern in choices:
        check = checks[plan_item]
        assert check["verdict"] == "PASS", (package, plan_item)
        lines = [line for line in check["stdout"]["text"].splitlines() if re.search(pattern, line)]
        lines = list(dict.fromkeys(lines))
        assert lines, (package, plan_item)
        limit = 4 if package.startswith("ecr-credential-provider") else 2
        if package == "libtss2":
            original = check["stdout"]["text"].splitlines()
            start = original.index(lines[0])
            lines = original[start:start + 2]
        relative = run.relative_to(ROOT) / check["stdout"]["artifact"]["path"]
        command = shlex.join(check["argv"])
        sections.append(proof(command, lines[:limit],
                              f"Construct check `{plan_item}`, context `{check['context']}`, "
                              f"expected exit {check['exit_code']}", relative))
    runlog = ROOT / "construct/execution" / job["name"] / "run.stdout"
    lines = [line for line in runlog.read_text().splitlines()
             if line.startswith("verdict:") or line.startswith("exit:")]
    assert len(lines) == 2
    if include_runner:
        sections.append(proof(shlex.join(job["argv"]), lines,
                              "Exact test-runner command, executed on the build host", runlog.relative_to(ROOT)))
    else:
        sections.append("This is the same run whose complete Construct command and verdict "
                        "appear in the corresponding Kubernetes section above.\n")
    return "\n".join(sections)


if __name__ == "__main__":
    complete = read("evidence/runtime-complete.json")
    assert complete["passed"] == 21 and complete["partial"] == 1 and complete["failed"] == 0
    assert complete["conformance_skipped_at_user_request"]
    cleanup = read("evidence/cleanup/complete.json")
    assert cleanup["cloud_cleanup_passed"] and cleanup["configuration_restored"]
    builds = read("evidence/package-builds-final.json")
    assert len(builds) == 56 and all(b["exit_code"] == 0 for b in builds)
    for attempt in range(60):
        identities = read("evidence/package-identities.json")
        if len(identities) == 56:
            break
        time.sleep(1)
    assert len(identities) == 56
    assert {(row["package"], row["architecture"]) for row in identities} == {
        (package, arch) for package in CONFIG["packages"] for arch in ["x86_64", "aarch64"]
    }
    matrix = read("construct/execution/matrix.json")
    retry_matrix = read("construct/execution/retry-matrix.json")
    all_jobs = matrix["jobs"] + retry_matrix["jobs"]
    superseded_runs = {job["supersedes"] for job in retry_matrix["jobs"]}
    matrix["jobs"] = [job for job in all_jobs if job["name"] not in superseded_runs]
    runtime = read("evidence/runtime-audit.json")
    assert len(matrix["jobs"]) == len(runtime) == 22
    product = Path(CONFIG["product"])
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=product, text=True).strip() == CONFIG["source_commit"]
    assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=product)
    sections = [package_section(p, v, matrix["jobs"], runtime) for p, v in CONFIG["packages"].items()]
    package_sections = "\n".join(sections)
    pr_sections = "\n".join(package_section(
        p, v, matrix["jobs"], runtime,
        include_runner=not (p.startswith("ecr-credential-provider-") or p == "aws-iam-authenticator"),
    ) for p, v in CONFIG["packages"].items())
    (ROOT / "package-sections.md").write_text(package_sections)
    build_examples = []
    all_build_proofs = []
    for build in builds:
        command = "cd " + shlex.quote(build["cwd"]) + "\n"
        command += " ".join(f"{k}={shlex.quote(v)}" for k, v in build["environment"].items()) + " "
        command += shlex.join(build["command"])
        lines = [line for line in Path(build["log"]).read_text().splitlines()
                 if "Build Done in" in line]
        assert lines, build
        excerpt = proof(command, lines[-1:], f"{build['package']}, {build['arch']}",
                        Path(build["log"]).relative_to(ROOT))
        all_build_proofs.append(excerpt)
        if build["package"] == "nvme-cli":
            build_examples.append(excerpt)
    (ROOT / "build-proofs.md").write_text("# All 56 package build commands and actual completion lines\n\n" +
                                        "\n".join(all_build_proofs))
    extra = next(r for r in runtime if r["test"] == "ephemeral-storage")
    extra_job = next(j for j in matrix["jobs"] if j["name"] == extra["run_id"])
    extra_log = ROOT / "construct/execution" / extra["run_id"] / "run.stdout"
    extra_lines = [line for line in extra_log.read_text().splitlines()
                   if line.startswith("verdict:") or line.startswith("exit:")]
    extra_proof = proof(shlex.join(extra_job["argv"]), extra_lines,
                        "Extra striped-storage integration test", extra_log.relative_to(ROOT))
    intro = f"""## Rerun at the final PR head

Source commit: `{CONFIG['source_commit']}`. All 28 requested package targets were
checked again after removing the standalone libnvme package. **Kubernetes
conformance was skipped at the user's explicit request.**

The results are **56 successful package build checks** (28 on x86_64 and 28 on
ARM), **21 passing runtime tests**, and **one PARTIAL result for RDMA**. RDMA
device discovery and active-port checks passed; no shipped test program exercises
RDMA data transfer. The 22 runtime tests ran independently in parallel.
ECS was repeated after restoring a missing build-host tool, for 23 total
attempts. The original failed attempt is retained below.

### What was tested

Bottlerocket is the operating system under the containers. The adjacent
`../bottlerocket-construct` checkout supplies the `brtest` program. It launches
temporary EC2 machines from our newly built AMIs (OS images), executes commands
against the host and its container workloads, saves the outputs and exit codes,
checks expectations, and removes its resources.

The complete x86_64 core kit and nine AMIs were rebuilt from this PR head:
Kubernetes 1.32–1.37, aws-dev, aws-ecs-4 and aws-mantle-1. The retained host-ctr
kernel-kit was reused with its digest unchanged. Package build checks used
existing build caches; this is not a claim of 56 clean builds from scratch.
Runtime tests ran on x86_64, not ARM.

The six Kubernetes tests verify node registration, readiness and private ECR
image pulls on the exact tested nodes. The custom aws-dev test image reserves
crash memory, disables encrypted storage for crash capture, and includes
open-vm-tools and the collector for their consumer tests. Those settings are
temporary test inputs, not product changes.

The current NVMe commands (`nvme id ctrl` and `nvme id ns`) avoid the deprecated
alias warning, and ghostdog's legacy binary-output consumer is checked separately.
The striped-storage test uses the shipped `xfs_spaceman -c info` command.
These are the previously validated test corrections.

An initial preparation check incorrectly required Readline in the 1.32 and 1.33
images, although their selected tests do not use it. Both image builds had
succeeded. The driver now checks the packages required by each variant's tests;
the Readline runtime test still runs on 1.37. Both preparation checks were rerun
successfully. [Original receipts and correction](evidence/inventory-check-recovery.json).
No product code or runtime assertion changed for this correction.

After the Kubernetes runs removed their temporary cluster access, follow-up
cleanup queries for four clusters could no longer authenticate. Their original
exit-7 logs are retained. A separate audit temporarily restored owned access
where needed and reused existing access on the other two clusters. It checked
that test workloads and node records belonging to terminated test instances
were gone, and obtained a clean Construct residue result for each cluster.
It then removed only its temporary access and verified the original access
entries were unchanged.
[Supplemental cleanup audit](evidence/supplemental-cleanup/summary.json).

The first ECS attempt failed at ECS Exec with exit 255 because the build host's
tool path lacked the Session Manager plugin. The plugin from the earlier
successful run was restored and its hash and version recorded. The complete,
unchanged ECS test was repeated on the same AMI and passed.
[Original failure](construct/execution/retest-20261215-ecs/result.json) ·
[Tool recovery](construct/execution/ecs-retry-preflight/plugin-recovery.json) ·
[Exact retry command](construct/execution/retry-matrix.json).

Every excerpt below is preceded by the exact recorded command that produced
it. Only selected original output lines are shown; links retain the full output.
Commands labeled `host-sheltie` run on the Bottlerocket host through Construct.
`kubectl-runner` uses Construct's temporary cluster configuration on the build
host; `aws-cli-runner` runs the AWS CLI there.
Construct supplies any fixture files or standard input declared by the test.
Nonzero exits can be expected successes: invalid configurations must fail,
and the healthy collector is deliberately stopped by timeout after ten seconds.

[Initial 22 test-runner commands](construct/execution/matrix.json) ·
[All 56 build commands and completion lines](build-proofs.md) ·
[Package and executable identities](evidence/package-identities.json) ·
[Independent result/hash audit](evidence/runtime-audit.json)

### Package build command examples

{chr(10).join(build_examples)}
"""
    closing = f"""### Extra storage integration check

Construct assembled two disposable local NVMe devices into a striped XFS
filesystem and checked the containerd/kubelet storage mounts and API listing.
This is a functional integration test, not a throughput measurement.

{extra_proof}

### Evidence and cleanup

Construct's evidence-schema validation and independent verdict calculation
passed for every run. Every referenced artifact hash and selected host
executable/library hash matched the saved build identity. Each running instance
used its assigned new AMI. The AMI inventories exclude standalone libnvme;
nvme-cli includes its integrated libnvme3 library.

All 23 test instances were terminated. The nine test AMIs and their snapshots
were removed, and no run-tagged network or storage resources remained. The six
warm EKS clusters and warm ECS cluster were preserved, with baseline access
entries unchanged. Temporary build configuration and the run-owned local
registry were removed. These AMI IDs are historical test identities and are
no longer launchable.

[Cloud cleanup](evidence/cleanup/cloud-complete.json) ·
[Local cleanup](evidence/cleanup/complete.json) ·
[Final result summary](evidence/runtime-complete.json)

The existing earlier evidence remains immutable. It includes the prior NVMe
warning failure and its successful retry, and the older Kubernetes conformance
results. Those conformance results are not results from this rerun.
"""
    report = "# Package retest: commands and actual output\n\n" + intro + "\n" + package_sections + "\n" + closing
    (ROOT / "report.md").write_text(report)
    pr_intro = intro.split("### Package build command examples", 1)[0]
    (ROOT / "pr-testing.md").write_text(pr_intro + "\n" + pr_sections + "\n" + closing)
    selected = set(ROOT.glob("*.py")) | {ROOT / "run.json", ROOT / "artifacts.json",
                ROOT / "planning.md", ROOT / "build-proofs.md", ROOT / "construct/run-parallel.py"}
    extensions = {".json", ".log", ".stdout", ".stderr", ".toml", ".lock", ".override", ".patch", ".txt"}
    for base in [ROOT / "evidence", ROOT / "construct/execution"]:
        for path in base.rglob("*"):
            if not path.is_file() or path.is_symlink() or path.suffix not in extensions:
                continue
            if "packaged" in path.parts and path.name != "identity.json":
                continue
            if path.parent in {ROOT / "evidence/preflight", ROOT / "construct/execution/prelaunch"} and path.stem in {"instances", "profiles", "pr"}:
                continue
            selected.add(path)
    artifact_count = 0
    for job in all_jobs:
        run = Path(job["repo"]) / "runs" / job["name"]
        selected.update([run / "evidence.json", run / "testing-done.md",
                         Path(job["repo"]) / "tests" / job["test"] / "test.toml"])
        native = json.loads((run / "evidence.json").read_text())
        for artifact in native["artifacts"]:
            path = run / artifact["path"]
            assert digest(path) == artifact["sha256"]
            selected.add(path)
            artifact_count += 1
    patterns = [
        r"-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----",
        r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
        r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b",
        r"k8s-aws-v1\.[A-Za-z0-9_-]+",
        r"(?i)[?&]X-Amz-Signature=[0-9a-f]{64}",
    ]
    for path in selected:
        text = path.read_text()
        for pattern in patterns:
            assert not re.search(pattern, text), path
    assert not subprocess.check_output(["git", "status", "--porcelain"], cwd=GITHUB)
    DEST.mkdir(exist_ok=False)
    exports = []
    for path in sorted(selected):
        relative = path.relative_to(ROOT)
        target = DEST / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        assert digest(path) == digest(target)
        exports.append({"path": str(relative), "bytes": path.stat().st_size, "sha256": digest(path)})
    (DEST / "README.md").write_text(report)
    (DEST / "export-manifest.json").write_text(json.dumps({
        "source_commit": CONFIG["source_commit"], "files": exports,
        "native_artifact_hashes_verified": artifact_count,
        "copied_byte_for_byte": True,
    }, indent=2) + "\n")
    for link in re.findall(r"\]\(([^)]+)\)", report):
        assert "://" in link or (DEST / link.split("#")[0]).exists(), link
    sums = [f"{digest(path)}  {path.relative_to(GITHUB)}" for path in sorted(GITHUB.rglob("*"))
            if path.is_file() and ".git" not in path.parts and path != GITHUB / "SHA256SUMS"]
    (GITHUB / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    subprocess.run(["sha256sum", "--quiet", "-c", "SHA256SUMS"], cwd=GITHUB, check=True)
    print(json.dumps({"report_characters": len(report), "exported_files": len(exports),
                      "native_artifacts_verified": artifact_count}, indent=2))
