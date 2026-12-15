# Package update test evidence

The [latest rerun after standalone libnvme removal](package-retest-20261215/README.md) covers source `ccace2a1bd45b6a58355b4db60b540ad0385b82d`: 56 passing package build checks, 21 passing runtime tests, and one RDMA PARTIAL result. Kubernetes conformance was skipped at the user's request. Each output excerpt has its command above it. Historical results below apply to their own recorded source and image identities.

The December 15 system and AWS package extension has [package-by-package explanations and actual logs](host-package-updates-20261215/README.md). Earlier results below retain their original source and image identities.

Additional updates to ECR providers 1.32.9 and 1.33.5 passed on December 15. See [their build and runtime evidence](ecr-provider-updates-20261215/README.md). The original December 14 results below retain their original source and AMI identities.

This evidence applies to core-kit commit `48735873f601d5b9ad70f55d26c75f6ebfa68adf` and tree
`2501c7374543c06c6e8082460c7d8288388f3136`, based on
`a86c2dc988f5c3c4ee6e4a264a3cf0918e8dd022`.
The twelve unsigned commits change 24 package files.

Tests ran on December 14, 2026. The [full report](report.md) includes the package
version matrix, build configuration, scope limits, and cleanup results.
The [final source audit](evidence/final-git-audit.json) confirms that all 24
committed package files match the tested inputs.

## Build evidence

| Check | Result | Evidence |
| --- | --- | --- |
| Twelve x86_64 package builds | PASS | [Commands, exit codes, and logs](evidence/build) |
| Twelve aarch64 package builds | PASS | [Report](evidence/build-aarch64/report.md), [all results](evidence/build-aarch64/summary.json) |
| Full x86_64 core-kit build and publication | PASS | [Build log](evidence/build/core-kit.log), [publication](evidence/core-kit-publication.json) |
| Six AWS Kubernetes AMI builds | PASS | [Build logs and image identities](evidence/variants) |
| Six license, dependency-ban, and source checks | PASS | [Recorded results](evidence/license-check-buildkit/original-license-success.json) |
| Reuse of host-ctr kernel-kit 9.8.2 | Digest match | [Original source and OCI digest](evidence/kernel-reuse.json) |

The builds use SDK 0.84.0. The six OS test checkouts used a temporary SDK override
to match the retained kernel artifact and updated core kit. The
[archived configuration](evidence/test-build-configuration/manifest.json)
records those settings. Package and image verification includes RPM hashes,
ELF architecture, binary versions, disk hashes, and AMI identity.

## Runtime results

The requested sibling `bottlerocket-construct` checkout was built at commit
`4ed89947671803413b24ba98b0d4093cd5a6d849`.
Its [build receipt](evidence/construct-preflight/construct-build/receipt.json)
records the command, source identity, and executable hash.

Thirteen parallel Construct runs passed with exit 0: six node-join and private
ECR pull tests, six filtered conformance suites, and one RSA/SHA-256 signing
fixture. All thirteen evidence validations and verdict replays also exited 0.
The [combined results](evidence/construct-preflight/combined-results.json)
preserve both attempts. The
[final verification](evidence/construct-preflight/final-verification.json)
records 52 matching primary-node binary hashes and 18 conformance node identities.

| Kubernetes | Passed | Failed | Pending | Skipped | Evidence |
| --- | ---: | ---: | ---: | ---: | --- |
| 1.32 | 372 | 0 | 0 | 6252 | [Full stdout](evidence/construct-preflight/attempt-2/conformance-full-logs/1.32/stdout.log) |
| 1.33 | 380 | 0 | 0 | 6361 | [Full stdout](evidence/construct-preflight/attempt-2/conformance-full-logs/1.33/stdout.log) |
| 1.34 | 385 | 0 | 0 | 6759 | [Full stdout](evidence/construct-preflight/attempt-2/conformance-full-logs/1.34/stdout.log) |
| 1.35 | 399 | 0 | 0 | 6956 | [Full stdout](evidence/construct-preflight/attempt-2/conformance-full-logs/1.35/stdout.log) |
| 1.36 | 404 | 0 | 0 | 7175 | [Full stdout](evidence/construct-preflight/attempt-2/conformance-full-logs/1.36/stdout.log) |
| 1.37 | 423 | 0 | 0 | 2783 | [Full stdout](evidence/construct-preflight/attempt-2/conformance-full-logs/1.37/stdout.log) |

Total: 2,363 passed and zero failed. These are filtered conformance results,
not full Kubernetes conformance certification. The suites focus on
`[Conformance]`, exclude `[Serial]`, `[Disruptive]`, `[Slow]`, and
`Garbage.collector`, and use four parallel processes with `--flake-attempts=3`.
The summaries have no Flaked field, so they do not establish zero retries.
Full pod stdout was captured separately with `kubectl logs --follow --tail=-1`;
JUnit was not exported.

Runtime coverage is x86_64. ARM coverage is compilation and package inspection.
The signing fixture covers local RSA key loading and signing, not a Roles
Anywhere credential exchange. AWS variants do not install kube-proxy, so its
coverage is the package builds.

Host hashes cover kubelet, the ECR provider, aws-signing-helper, and
aws-iam-authenticator on each smoke/signing node and each conformance primary
node. The other conformance nodes have independent AMI and Ready-node identity
checks, without individual binary hashes.

## Per-run evidence

Each native evidence file includes recorded expectations, commands, timestamps,
exit codes, output hashes, and verdicts. Its referenced stdout and stderr
artifacts are included byte-for-byte.

| Run | Checks | Native evidence | Invocation |
| --- | --- | --- | --- |
| `pkg-20261214-1-32-conformance-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/1.32-conformance/runs/pkg-20261214-1-32-conformance-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/1.32-conformance/runs/pkg-20261214-1-32-conformance-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-1-32-conformance-r2/run.command.json) |
| `pkg-20261214-1-32-smoke-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/1.32-smoke/runs/pkg-20261214-1-32-smoke-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/1.32-smoke/runs/pkg-20261214-1-32-smoke-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-1-32-smoke-r2/run.command.json) |
| `pkg-20261214-1-33-conformance-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/1.33-conformance/runs/pkg-20261214-1-33-conformance-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/1.33-conformance/runs/pkg-20261214-1-33-conformance-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-1-33-conformance-r2/run.command.json) |
| `pkg-20261214-1-33-smoke-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/1.33-smoke/runs/pkg-20261214-1-33-smoke-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/1.33-smoke/runs/pkg-20261214-1-33-smoke-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-1-33-smoke-r2/run.command.json) |
| `pkg-20261214-1-34-conformance-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/1.34-conformance/runs/pkg-20261214-1-34-conformance-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/1.34-conformance/runs/pkg-20261214-1-34-conformance-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-1-34-conformance-r2/run.command.json) |
| `pkg-20261214-1-34-smoke-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/1.34-smoke/runs/pkg-20261214-1-34-smoke-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/1.34-smoke/runs/pkg-20261214-1-34-smoke-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-1-34-smoke-r2/run.command.json) |
| `pkg-20261214-1-35-conformance-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/1.35-conformance/runs/pkg-20261214-1-35-conformance-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/1.35-conformance/runs/pkg-20261214-1-35-conformance-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-1-35-conformance-r2/run.command.json) |
| `pkg-20261214-1-35-smoke-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/1.35-smoke/runs/pkg-20261214-1-35-smoke-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/1.35-smoke/runs/pkg-20261214-1-35-smoke-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-1-35-smoke-r2/run.command.json) |
| `pkg-20261214-1-36-conformance-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/1.36-conformance/runs/pkg-20261214-1-36-conformance-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/1.36-conformance/runs/pkg-20261214-1-36-conformance-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-1-36-conformance-r2/run.command.json) |
| `pkg-20261214-1-36-smoke-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/1.36-smoke/runs/pkg-20261214-1-36-smoke-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/1.36-smoke/runs/pkg-20261214-1-36-smoke-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-1-36-smoke-r2/run.command.json) |
| `pkg-20261214-1-37-conformance-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/1.37-conformance/runs/pkg-20261214-1-37-conformance-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/1.37-conformance/runs/pkg-20261214-1-37-conformance-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-1-37-conformance-r2/run.command.json) |
| `pkg-20261214-1-37-smoke-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/1.37-smoke/runs/pkg-20261214-1-37-smoke-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/1.37-smoke/runs/pkg-20261214-1-37-smoke-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-1-37-smoke-r2/run.command.json) |
| `pkg-20261214-signing-r2` | [Checks](evidence/construct-preflight/attempt-2/lanes/signing/runs/pkg-20261214-signing-r2/testing-done.md) | [Native evidence](evidence/construct-preflight/attempt-2/lanes/signing/runs/pkg-20261214-signing-r2/evidence.json) | [Command receipt](evidence/construct-preflight/attempt-2/execution/pkg-20261214-signing-r2/run.command.json) |

## Attempt history and cleanup

The first thirteen attempts stopped before provisioning because isolated test
directories lacked documentation referenced by Construct's allowlist. The retry
copied the original documentation without changing policy and used fresh run IDs.
Those refusals remain recorded and are excluded from runtime pass counts.

Four original warm-cluster cleanup audits exited 7 after temporary access was
removed. [Supplemental authenticated checks](evidence/construct-preflight/attempt-2/supplemental-cleanup/summary.json)
verified absence of the run's Nodes and namespaces, preserved baseline access,
and removed the temporary access. Original exit-7 receipts remain intact.

The [final cloud readback](evidence/construct-preflight/attempt-2/final-cleanup-readback/summary.json)
verified 25 terminated instances, six deleted test stacks, and no remaining
run-tagged network or storage resources. All six existing warm clusters were
preserved. The [image cleanup](evidence/cleanup/images-complete.json) confirms
removal of the six AMIs and twelve snapshots. The
[local cleanup](evidence/cleanup/local-complete.json) records registry removal
and restoration of test configuration.

The [independent runtime review](evidence/package-review/runtime-review.md)
found no unresolved findings. Its
[receipt manifest](evidence/package-review/runtime-review-final.json) contains
SHA-256 hashes, not cryptographic signatures.

## Evidence integrity

This is a curated copy of retained evidence, not a complete build workspace.
The exported source files are byte-for-byte copies. Absolute paths in receipts
record the original execution context. Credentials, kubeconfigs, tool binaries,
source archives, RPMs, and disk images are not part of this publication.
The test AMIs have been deleted after verification.

`SHA256SUMS` covers every published file except itself. To check the downloaded
evidence branch, run:

```sh
sha256sum -c SHA256SUMS
```

The [export manifest](export-manifest.json) lists each copied source receipt.
All 884 native stdout/stderr artifact hashes were checked before
publication. These receipts report tests run before the PR was opened; they are
not GitHub Actions results.
