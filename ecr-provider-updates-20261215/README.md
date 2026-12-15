# Additional ECR credential provider updates

Both additions to PR 12 passed their builds and Construct runtime tests on
December 15, 2026. Product commit: `282a79638172ea1fb42ba6d3e2708b7e01edb9db`.

| Package | Target | Package builds | Private ECR pull | Runtime evidence |
| --- | --- | --- | --- | --- |
| `ecr-credential-provider-1.32` | 1.32.9 | PASS on x86_64 and aarch64 | PASS | [Run log](construct/execution/ecr-20261215-1-32-smoke/run.stdout), [checks](construct/lanes/1.32-smoke/runs/ecr-20261215-1-32-smoke/testing-done.md), [native evidence](construct/lanes/1.32-smoke/runs/ecr-20261215-1-32-smoke/evidence.json) |
| `ecr-credential-provider-1.33` | 1.33.5 | PASS on x86_64 and aarch64 | PASS | [Run log](construct/execution/ecr-20261215-1-33-smoke/run.stdout), [checks](construct/lanes/1.33-smoke/runs/ecr-20261215-1-33-smoke/testing-done.md), [native evidence](construct/lanes/1.33-smoke/runs/ecr-20261215-1-33-smoke/evidence.json) |

## Source and build verification

The updates change four files: the source manifest and RPM spec for each package.
Source archives passed SHA-512 verification. Both existing ECR endpoint patches
apply unchanged. The modules require Go 1.26.0; both architectures built with
the pinned SDK's Go 1.26.12.

The [four package build results](evidence/package-builds.json) record commands,
architectures, start/end times, and exit codes. Logs are in
[x86_64](evidence/build-x86_64) and [aarch64](evidence/build-aarch64).
[RPM and ELF inspection](evidence/package-identities.json) records the target
versions, RPM hashes, executable hashes, architecture, and Go version.

The [two new unsigned DCO commits](evidence/commits.json) extend the original
twelve commits. The [final Git audit](evidence/source/final-git-audit.json)
records fourteen commits, 28 changed package files, and matching tested source.
The [source delta](evidence/source/change.patch) contains only these two additions.

The complete x86_64 core kit [built](evidence/core-kit.log) and
[published](evidence/core-publish.log) successfully. The retained host-ctr
kernel-kit 9.8.2 was [republished without rebuilding](evidence/kernel-reuse.json);
its OCI digest still matches the previous artifact. The two AWS Kubernetes
variants used SDK 0.84.0 through temporary test configuration.
[Variant evidence](evidence/variants) includes build logs, resolved kit locks,
imported RPM hashes, disk hashes, and the exact registered AMIs.

## Runtime verification

The requested `../bottlerocket-construct` checkout built successfully at
`4ed89947671803413b24ba98b0d4093cd5a6d849`. Its executable SHA-256 was
`dd551e196de075265c5962d48723e8357228fa72f90c712c1397719282f2670b`.
[Runner identity](evidence/preflight/construct.json) and
[build receipt](evidence/preflight/command-4.json).

Two `brtest run kubernetes` jobs ran in parallel, using the new x86_64 AMIs and
the matching pre-existing `construct-warm-1-32` and `construct-warm-1-33`
clusters. Both runs, both evidence validations, and both verdict replays exited 0.

Each test verified that the exact instance joined EKS and reached Ready. A pod
pinned to that node pulled the private ECR probe with `imagePullPolicy: Always`
and no image-pull secret. The pod completed with the expected image digest and
unique run marker. Package inventory confirmed provider versions 1.32.9 and
1.33.5. Eight host-binary observations matched the expected RPM bytes: the ECR
provider, kubelet, signing helper, and IAM authenticator on each node.
[Verified results](evidence/runtime-results.json).

ARM coverage is compilation and package inspection. These provider additions
were tested with authenticated private ECR pulls. The earlier Kubernetes
conformance results remain evidence for the December 14 AMIs at commit
`48735873f601d5b9ad70f55d26c75f6ebfa68adf`; conformance was not rerun for these
two provider-only changes. The original skill classifier skips these providers;
Construct explicitly covers them through its `kubernetes` test.

## Cleanup

Construct's original follow-up audit exit codes are preserved. Supplemental
authenticated checks verified that the exact test Nodes and namespaces were
absent, preserved baseline cluster access, and removed their temporary access.
The first 1.33 audit received a transient authorization error and removed its
temporary access on exit. Its retry used bounded authorization waits; both
attempts are retained. [Final audit results](evidence/cleanup-audit-final.json),
[first attempt](construct/supplemental-cleanup/summary.json), and
[1.33 retry](construct/supplemental-cleanup-retry/summary.json).

Final AWS readback verified both instances terminated, no run-tagged network
or storage resources, and preservation of both warm clusters and their
baseline access entries. Both test AMIs and all four snapshots were removed.
The run-owned registry was removed and temporary build configuration restored.
[Cloud cleanup](evidence/cleanup/cloud-complete.json) and
[local cleanup](evidence/cleanup/complete.json).

## Evidence integrity

This directory contains byte-for-byte copies of selected original receipts.
The [export manifest](export-manifest.json) records their SHA-256 hashes.
All 116 referenced native stdout/stderr hashes were verified
before publication. Kubeconfigs, credentials, binaries, RPMs, and disk images
are excluded. Absolute paths in receipts record the execution context.

The repository-root `SHA256SUMS` covers both the original and additional evidence:

```sh
sha256sum -c SHA256SUMS
```
