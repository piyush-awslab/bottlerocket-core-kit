# Independent package review

The twelve package updates have no remaining static review findings after the
Go compiler selection fix described below. Package builds and Construct runtime
tests remain separate gates owned by the parent agent.

The reviewed baseline is core-kit commit
`a86c2dc988f5c3c4ee6e4a264a3cf0918e8dd022`. The review ran in a separate agent
context using the same model family. It changed no package files.

## Finding fixed

`aws-signing-helper` 1.8.7 declares `go 1.27.5`, while the pinned SDK 0.84.0
defaults to Go 1.26. The parent added `export GO_MAJOR="1.27"` before
`%set_cross_go_flags`; the reviewer re-read that change.

The SDK Docker image environment declares `GO_MAJOR=1.26`. A read-only SDK
container reported default Go 1.26.12 and selected Go 1.27.5. The SDK source
corroborates the installed Go version and default in `Dockerfile` at the reviewed
SDK checkout.

The pinned `build/tools/docker-go` vendoring wrapper does not pass `GO_MAJOR`
through. The SDK's `GOTOOLCHAIN=auto` permits the Go tool to acquire the toolchain
required by the module during vendoring. The spec compiler selection applies to
the package build. The four ECR modules and the checked updated `golang.org/x`
dependencies declare Go 1.26.0 and do not need that override.

## Checks

- Recomputed SHA-512 for all twelve downloaded archives and compared each with
  its current Cargo manifest and source receipt.
- Checked all six exact EKS-D manifests against package source URLs, source
  hashes, release numbers, and Kubernetes git tags.
- Resolved RPM version macros for all packages, including the literal `rpmver`
  values in ECR 1.35 and 1.37.
- Confirmed every package retains `Release: 1%{?dist}` and all Epoch declarations
  are unchanged.
- Extracted each ECR archive's original credential-provider source and
  independently ran `git apply --check` on the retained endpoint patch.
- Inspected the diff for unrelated changes. Source numbering, installation
  layout, ownership, permissions, attribution, license directives, and patches
  remain the repository's existing definitions.
- Ran `git diff --check` successfully.

The checks are recorded in `verification.json` and the per-package verification
files. `reviewed.diff` contains the final diff; `review-summary.json` records its
SHA-256 digest.

## Release context

Primary GitHub release responses are retained as `*.release.json`. Per-package
notes distinguish upstream changes from the binaries Bottlerocket actually
builds.

The six EKS-D releases retain the existing Kubernetes patch versions. Their
release notes describe security patches in kube-apiserver and
kube-controller-manager; this does not by itself establish that a Bottlerocket
node vulnerability was fixed. Bottlerocket builds kubelet, kube-proxy, and pause
from those archives.

The ECR provider updates include refreshed Go dependencies. The release notes
also list cloud-controller behavior changes, which are context rather than
changes to a Bottlerocket-shipped cloud controller.

The signing-helper update includes the 1.8.6 serve endpoint/header and
credential-refresh fixes plus the 1.8.7 certificate-copy change for Windows and
Go/security dependency updates.

The later-added aws-iam-authenticator update moves the synced baseline from
0.7.24 to 0.7.25. Its release raises Go to 1.27.4, updates dependencies for CVE
mitigation, and rejects unresolved server regions at startup. The existing
Go 1.27 selection uses SDK Go 1.27.5 and requires no change.

The primary publication dates differ from the request's dates for ECR and
signing-helper: the ECR target releases were published December 8, and
signing-helper 1.8.7 December 11. This does not affect the requested version
targets.

## Limits

This review establishes source identity, packaging consistency, compiler
requirements, and patch applicability. It did not build packages or run
Construct. Build results, architecture coverage, image provenance, and runtime
behavior must be reported from the parent run's actual evidence.
