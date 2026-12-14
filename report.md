# Bottlerocket package updates

Status: complete. All twelve updates are committed unsigned; package builds,
six AMI builds, thirteen Construct runtime tests, and scoped cleanup passed.

Product checkout: `repos/bottlerocket-core-kit`.
Branch: `work/package-updates-20261214`.
Base: `a86c2dc988f5c3c4ee6e4a264a3cf0918e8dd022`.
Head: `48735873f601d5b9ad70f55d26c75f6ebfa68adf`.

## Repository synchronization

Ten task checkouts and their fork default branches were synchronized with
`bottlerocket-os`: Bottlerocket, core-kit, kernel-kit, Twoliter, SDK,
admin-container, control-container, settings-sdk, project-website, and
test-system. Five forks needed fast-forwards; five were already current.
Existing feature checkouts were preserved.
[Synchronization receipts](evidence/sync/results.json).

## Package changes

| Package | Synced baseline | Target | Commit |
| --- | --- | --- | --- |
| kubernetes-1.32 | EKS-D 45 | EKS-D 46 | `01c9717b0994` |
| kubernetes-1.33 | EKS-D 35 | EKS-D 36 | `c492ce688643` |
| kubernetes-1.34 | EKS-D 26 | EKS-D 27 | `6e7c62709197` |
| kubernetes-1.35 | EKS-D 17 | EKS-D 18 | `02dff9e31ff8` |
| kubernetes-1.36 | EKS-D 11 | EKS-D 12 | `e88f74ad27b0` |
| kubernetes-1.37 | EKS-D 5 | EKS-D 6 | `03aa2cd5edcc` |
| ecr-credential-provider-1.34 | 1.34.3 | 1.34.4 | `ff06d0a1f90e` |
| ecr-credential-provider-1.35 | 1.35.2 | 1.35.3 | `60b9fc5c5935` |
| ecr-credential-provider-1.36 | 1.36.1 | 1.36.2 | `735345a33ebd` |
| ecr-credential-provider-1.37 | 1.37.0 | 1.37.1 | `92ba2ab02599` |
| aws-signing-helper | 1.8.5 | 1.8.7 | `6f140f51f099` |
| aws-iam-authenticator | 0.7.24 | 0.7.25 | `48735873f601` |

The synchronized upstream already contained aws-iam-authenticator 0.7.24.
Each package has its own unsigned, DCO signed-off commit. Global signing
configuration was preserved. The product working tree is clean.
[Commit receipts](evidence/commits/commits.json) and
[signature verification](evidence/commits/signature-verification.json).
The [final Git audit](evidence/final-git-audit.json) confirms all 24 tested source
files are unchanged and the working tree is clean.

All source archives passed SHA-512 verification. Kubernetes source hashes also
match the exact EKS-D manifests. Its Kubernetes patch versions remain
1.32.13, 1.33.13, 1.34.12, 1.35.9, 1.36.5, and 1.37.1.
All four existing ECR endpoint patches still apply.
aws-signing-helper now selects Go 1.27, satisfying its Go 1.27.5 requirement
with the existing SDK. aws-iam-authenticator already selected Go 1.27.
[Source identity](evidence/source-identity.json) and
[independent review](evidence/package-review/report.md).

## Build verification

- All twelve x86_64 package builds passed.
- All twelve aarch64 package builds passed in a separate checkout while the
  x86_64 builds ran. ARM verification covers compilation and package contents;
  no ARM runtime tests were requested or run.
- The complete x86_64 core kit built and published successfully.
- The retained host-ctr kernel-kit 9.8.2 was republished without rebuilding.
  Its digest matches the previous artifact.
- All six original OS license, dependency-ban, and source checks passed.

Evidence: [x86_64 build receipts](evidence/build),
[ARM report](evidence/build-aarch64/report.md),
[core publication](evidence/core-kit-publication.json),
[kernel reuse](evidence/kernel-reuse.json), and
[license checks](evidence/license-check-buildkit/original-license-success.json).

The builds use SDK 0.84.0. The isolated OS test checkouts use a temporary SDK
override to match the retained kernel artifact and updated core kit.
Product changes remain limited to the twelve packages.

## AMI and runtime verification

Six x86_64 AWS Kubernetes images built and registered successfully. The pipeline
verified their imported RPM hashes, kit locks, image disk hashes, and AMI
owner and architecture. Runtime tests additionally check actual host binary
hashes. AMI names include the disk-content digest to prevent accidental reuse.

| Kubernetes | Test AMI, deleted after verification |
| --- | --- |
| 1.32 | `ami-0d4e565c63d9ef551` |
| 1.33 | `ami-0e20ae3a40a17db44` |
| 1.34 | `ami-0b3b78284ae3153b6` |
| 1.35 | `ami-00defbe1c5cd8f600` |
| 1.36 | `ami-0dfe40343a72ed6e3` |
| 1.37 | `ami-0930930b38801c9b0` |

[Verified AWS image identities](evidence/variants/aws-images.json).

The requested sibling `bottlerocket-construct` checkout was built successfully
with `cargo build --release --locked -p brtest --bin brtest`.
[Build receipt](evidence/construct-preflight/construct-build/receipt.json).

The parallel matrix contains thirteen jobs:

- Six node-join and private ECR pull tests against matching warm EKS clusters.
- Six filtered Kubernetes conformance runs on disposable clusters.
- One RSA/SHA-256 signing test against an OpenSSL fixture.

All thirteen Construct runs reported PASS with exit 0. Evidence validation and
verdict replay passed for every run. All six filtered conformance suites,
six smoke tests, and the signing test passed.
[Combined attempts and results](evidence/construct-preflight/combined-results.json).
[Final runtime verification](evidence/construct-preflight/final-verification.json)
records 52 matching primary-node binary-hash observations and all eighteen
conformance instance identities.

| Kubernetes | Passed | Failed | Pending | Skipped |
| --- | ---: | ---: | ---: | ---: |
| 1.32 | 372 | 0 | 0 | 6,252 |
| 1.33 | 380 | 0 | 0 | 6,361 |
| 1.34 | 385 | 0 | 0 | 6,759 |
| 1.35 | 399 | 0 | 0 | 6,956 |
| 1.36 | 404 | 0 | 0 | 7,175 |
| 1.37 | 423 | 0 | 0 | 2,783 |

Total: 2,363 passed, zero failed. The summaries do not report a Flaked field;
no zero-flake claim is made.
[Full-log receipts](evidence/construct-preflight/attempt-2/conformance-full-logs/summary.json).

The first matrix attempt stopped before provisioning because the isolated test
directories lacked documentation referenced by Construct's allowlist. The retry
copied the original documentation without changing allowlist policy and used
fresh run IDs. All thirteen original refusals remain recorded as not run.

Filtered conformance excludes Serial, Disruptive, Slow, and garbage-collector
cases and uses four parallel processes with `--flake-attempts=3`; it is not full
conformance certification. Full pod logs are captured separately because the
runner may retain only the final 400 lines. JUnit files are not exported.
The signing test verifies local key loading and signing, not a Roles Anywhere
credential exchange.

AWS variants do not install kube-proxy, so its verification is limited to the
package builds. Runtime identity checks cover kubelet, the ECR credential
provider, aws-signing-helper, and aws-iam-authenticator. These four binary-hash
checks cover each smoke/signing node and the primary node of each conformance
cluster. Separate AWS responses verify the intended AMI on all eighteen
conformance nodes, matched to their Ready Kubernetes provider IDs.
[Independent instance review](evidence/package-review/runtime-conformance-instance-review.json).

## Cleanup

Smoke and signing cleanup is complete. Four original Construct cleanup audits
returned exit 7 after their temporary Kubernetes access was removed.
Supplemental checks briefly recreated tagged access, confirmed the exact test
instances terminated and run namespaces/Nodes absent, then removed that access.
Baseline access entries were preserved. The original exit-7 results remain
recorded alongside the successful supplemental checks.
[Supplemental cleanup](evidence/construct-preflight/attempt-2/supplemental-cleanup/summary.json)
and [independent review](evidence/package-review/runtime-supplemental-cleanup-review.json).

Final readback verified all 25 test instances terminated, no remaining tagged
volumes or network resources, and six deleted EKS stacks with their twelve
access entries and six IAM roles. All six warm clusters were preserved, with
the run's Kubernetes Nodes and namespaces absent.
[Runtime cleanup readback](evidence/construct-preflight/attempt-2/final-cleanup-readback/summary.json).

The six private test AMIs and twelve snapshots were removed and their absence
verified. The run-owned registry container and volume were removed; all other
containers remained. Temporary configuration in the six OS test checkouts was
restored, and run-owned registry overrides were removed.
[Image cleanup](evidence/cleanup/images-complete.json) and
[local cleanup](evidence/cleanup/local-complete.json).

Local source archives, kit archives, RPMs, image disks, and evidence are retained.
The exact test configuration is archived in
[the build-configuration manifest](evidence/test-build-configuration/manifest.json).
