# Mantle API exec isolation

AWS Mantle images omit API exec support from both `apiclient` and `apiserver`.
Other variant families retain it. The implementation compiles two editions of
each binary and selects the appropriate packages when assembling an image.

The central decision is to express this policy through
`variant-family(aws-mantle)`. Exec availability belongs to the variant family's
policy; it should not change when an image adopts a different boot format.

## Feature and scope

`apiclient exec` runs a command in a host container through the API server's
`/exec` endpoint. In a Mantle image, the client command, its help text, the server
endpoint implementation, and the server's exec-specific options are compiled
out. An exec-enabled client brought onto the image cannot restore the missing
server route.

Ordinary API operations remain available, including settings reads and writes.
The lockdown handler also remains: constants it shares with exec live outside
the gated exec module. This change removes the API exec capability; it does not
establish a general prohibition on process execution or change other management
interfaces.

The family selector covers AWS Mantle across versions and flavors, including
FIPS, NVIDIA, and Mantle-next variants that declare this family. This deliberately
broadens the original `aws-mantle-1*` wording to the AWS Mantle family. It does not
automatically cover a future Mantle variant on another platform.

## Why `variant-family`

Twoliter derives a variant's default family from its platform and runtime. For
example, `aws-mantle-1-fips` belongs to `aws-mantle`; the version and flavor do not
change that identity. Variant metadata exposes the family as an RPM capability:

```spec
Provides: %{_cross_os}variant-family(%{_cross_variant_family})
```

The API packages consume this existing capability. No new manifest flag,
variant-name parser, or settings dependency is needed. The core kit already uses
family capabilities for other package decisions, including AWS Kubernetes and
ECS integration.

The first implementation followed the initial UKI-based selection rule.
The December 9 follow-up changed selection to `variant-family(aws-mantle)`
because non-Mantle variants may also adopt UKI.
Those variants must retain exec.
Conversely, an AWS Mantle image should still omit exec if its boot format changes.

| Declared family | UKI | API edition |
| --- | --- | --- |
| `aws-mantle` | Enabled | No exec |
| `aws-mantle` | Disabled | No exec |
| Another family | Enabled | Exec |
| Another family | Disabled | Exec |

FIPS mode and architecture do not alter this selection. The hypothetical boot
format combinations above define package policy; they do not claim that every
combination is a supported bootable image.

We considered these alternatives:

| Selector | Reason for choosing family instead |
| --- | --- |
| `image-feature(uki-image)` | Describes boot format. Its adoption by another family must not remove exec there. |
| Encryption, ephemeral keys, or disabled in-place updates | Describe separate capabilities. Even a feature currently exclusive to Mantle is not a durable identity contract. |
| Exact variant names | Require maintenance for every new version or flavor. Appropriate only when the intended policy is a deliberate allowlist. |
| `settings-plugin(aws-mantle-1)` | Couples API policy to a versioned settings package that can evolve independently. |
| `variant-runtime(mantle)` | Would apply to Mantle on every platform. Family expresses the chosen AWS-specific scope. |
| Platform, FIPS, NVIDIA, or architecture | Either include unrelated families or omit members of the Mantle family. |

Variant manifests can override their family metadata. Package selection follows
the declared family, so a future override must be reviewed against this policy.

## Implementation decisions

**Remove the implementation at compile time.** Both crates define a default-on
Cargo feature named `exec`. Existing default builds retain their behavior.
Disabling the feature removes the client command and server route, rather than
leaving them available behind a runtime setting.

Under the SDK's build settings, the client no-exec build explicitly retains TLS:

```sh
cargo build -p apiclient --no-default-features --features tls
cargo build -p apiserver --no-default-features
```

`#[cfg(feature = "exec")]` gates remove the implementation and its references.
Exec-only direct dependencies are optional and activated through `dep:...`
entries in the feature.
The server's `exec` feature also enables `actix-web/ws`.
The gates remove code, while optional dependencies remove unnecessary direct dependencies.
Shared crates remain available, and an optional direct dependency may still
appear transitively elsewhere in the dependency graph.

**Select packages during image assembly.** The reusable core kit contains both
editions. DNF chooses the edition using the image's metadata; the kit build does
not need a variant-specific compile-time branch. Rust expresses the generic
`exec` capability, while packaging owns the Mantle-specific policy.

For both the client and server, the no-exec package requires the Mantle family,
and the exec package conflicts with it:

| Edition | Family constraint |
| --- | --- |
| No exec | `Requires: %{_cross_os}variant-family(aws-mantle)` |
| Exec | `Conflicts: %{_cross_os}variant-family(aws-mantle)` |

The actual package definitions also retain their common-package dependencies
and mutual exclusion between editions. The OS requires one client edition and
one server edition. These constraints reject the wrong edition instead of
depending on the solver's preference between otherwise interchangeable
packages.

**Preserve the installed interface.** The `apiserver` common package retains its
service, sysusers configuration, and shared directory. The `apiclient` common
package requires its existing `apiclient(binaries)` capability, provided by
either edition.

The build snapshots each edition before building the next, using `.exec` and
`.no-exec` staging suffixes. RPM's `RemovePathPostfixes` removes those suffixes
from the package payload. Images still install `/usr/bin/apiclient` and
`/usr/bin/apiserver`; service definitions and callers need no wrapper or
alternate command path.

## Adaptation to current `develop`

The December 16 rebase targets upstream commit `24df2616`. Two intervening
upstream changes required conflict resolution:

- **Crypto-provider integration, `d63f4bbb`.** Retain upstream's
  `bottlerocket-crypto-provider` setup, TLS dependency wiring, and error handling
  alongside the exec gates.
- **FIPS package consolidation, `e27e7906`.** Follow upstream's single binary
  layout and runtime crypto-provider selection. Do not restore the removed
  `fips` Cargo feature, separate FIPS client RPMs, or `/usr/fips` overlay paths.

The original PR built six API payloads: normal and FIPS clients, each with and
without exec, plus the two server editions. The rebased implementation builds
four: a static client and a dynamically linked server, each with and without
exec. `apiclient-exec` and `apiclient-no-exec` now own their binary payloads
directly, removing the extra client binary-package layer.

The client's TLS provider selects its algorithms from the kernel FIPS flag
at runtime, through `/proc/sys/crypto/fips_enabled`.
The Mantle family determines exec availability independently of that behavior.

## Verification

Validation of the December 16 implementation at `12465a85` used SDK 0.84.0
and Twoliter 0.28.0.
Both architecture builds passed.
Checks verified 43 non-debug OS RPMs and all four API payloads per architecture,
including their release identity, ELF architecture, and canonical paths.

Real DNF resolution passed 18 selection cases and eight wrong-edition rejection
cases using the new RPMs.
The matrix varies family, UKI, FIPS, and architecture.
It proves that Kubernetes with UKI retains exec and Mantle without UKI omits it.
These are API package-selection checks, not full image builds.

The affected Rust tests passed with exec enabled and disabled, both with and
without client TLS.
Formatting and focused Clippy checks passed.
Local server probes returned HTTP 200 for `/report` in both editions.
The no-exec server returned HTTP 404 for `/exec`; the enabled server reached its
WebSocket handler.
These probes verify route registration, not host-container command execution.

The dependency audit reported 15 advisory errors that also occur on unchanged
upstream develop.
Dependency bans, licenses, and sources passed.
The audit remains a failed check.

Earlier validation at `d3314c75`, before the FIPS consolidation, established:

- SDK OS package builds for x86_64 and aarch64, including all six API payloads
  per architecture.
- Eighteen successful DNF selection cases and eight wrong-edition rejection
  cases, varying family, UKI, FIPS, and architecture.
- Four booted-image API checks: Mantle and Kubernetes on normal x86_64 and FIPS
  aarch64 images. Mantle rejected exec in its installed client and returned HTTP
  404 to an exec-enabled client. Kubernetes preserved command output and exit
  status 23. Ordinary API reads and writes worked in all four cases.

Those boot results are historical evidence for the feature and family policy.
No fresh image boot tests were run for the rebased binaries.
The experimental UKI
combinations and Mantle-next cases were dependency-resolution checks. The boot
tests covered standalone API behavior, not Kubernetes registration or
conformance.

## Source map

- [Package selection, build, and payload layout](../packages/os/os.spec).
- [Client feature and dependencies](../sources/api/apiclient/Cargo.toml),
  [command handling](../sources/api/apiclient/src/main.rs), and
  [CLI tests](../sources/api/apiclient/tests/cli.rs).
- [Server feature and dependencies](../sources/api/apiserver/Cargo.toml),
  [route registration](../sources/api/apiserver/src/server/mod.rs), and
  [CLI tests](../sources/api/apiserver/tests/cli.rs).
- [Upstream crypto-provider behavior](../sources/bottlerocket-crypto-provider/src/lib.rs).
- [Family derivation in Twoliter v0.28.0](https://github.com/bottlerocket-os/twoliter/blob/0ccc6ccaa9428aa7e0eab9a6261c0d0da5bac4c3/tools/bottlerocket-variant/src/lib.rs#L272)
  and [manifest overrides](https://github.com/bottlerocket-os/twoliter/blob/0ccc6ccaa9428aa7e0eab9a6261c0d0da5bac4c3/tools/bottlerocket-variant/src/lib.rs#L194).
- [Family capability in Twoliter's metadata RPM](https://github.com/bottlerocket-os/twoliter/blob/0ccc6ccaa9428aa7e0eab9a6261c0d0da5bac4c3/twoliter/embedded/metadata.spec#L14).
- [Original requirement](https://github.com/piyush-awslab/bottlerocket-core-kit/issues/4)
  and [family-selector follow-up](https://github.com/piyush-awslab/bottlerocket-core-kit/commit/d3314c75006bd524a6049f2db709426a5301e350).
- [Upstream TLS-provider change](https://github.com/bottlerocket-os/bottlerocket-core-kit/commit/d63f4bbb213eda4b98ea630e00f39f5b72137915)
  and [FIPS package consolidation](https://github.com/bottlerocket-os/bottlerocket-core-kit/commit/e27e7906b95a64158e27bd5c1f5958a1e73846ed).

The original progression is retained in the three implementation commits:
compile-time gates, package editions initially selected by image feature, and
the correction to family-based selection.
