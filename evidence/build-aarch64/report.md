# Aarch64 package verification

All twelve requested package builds passed:
aws-signing-helper, aws-iam-authenticator, the four ECR providers, and
Kubernetes 1.32 through 1.37.
No ARM-specific source changes were needed.

The isolated checkout is `../../arm-core-kit`.
It uses the same 24 changed package files as the product checkout.
[Final source verification](final-source-identity.json) checks their content
hashes against both the original copied inputs and the current product files.

Each package was built sequentially in this checkout while the parent performed
the x86_64 builds:

```sh
ARCH=aarch64 PACKAGE=<Cargo-package-name> \
  make twoliter build-package \
  -e BUILDSYS_UPSTREAM_SOURCE_FALLBACK=true \
  -e BUILDSYS_JOBS=4
```

The wrapper used Twoliter 0.28.0 and SDK 0.84.0.
[Toolchain identity](toolchain-identity.json) records the binary checksum,
SDK image identity, project configuration, and lock.
Cargo emitted the existing warnings about the glibc build dependency.

[The combined summary](summary.json) contains all twelve command receipts,
exit codes, RPM identities, and binary identities.
Independent inspection verified:

- [30 RPMs](rpm-identities.json), with the requested versions and aarch64
  architecture.
- [18 Go executables](binary-identities.json), each with an AArch64 ELF header.
- Go 1.27.5 in aws-signing-helper and aws-iam-authenticator; Go 1.26.12 in
  the Kubernetes and ECR executables.

`inspect-binaries.py` removes each expected output before extracting it from the
RPM, so a repeated inspection cannot accept an older extracted file.
`finalize.py` reruns the source, RPM, and binary checks.

The original `results.json` and `complete.json` describe the first eleven-package
loop. IAM was added afterward and has its own command receipt.
The original loop's RPM lookup expected an architecture subdirectory and produced
empty `rpm_files` fields; `summary.json` supplies the independently collected
identities from the actual per-package RPM directories.

This verifies cross-compilation and package contents, not ARM runtime behavior.
No ARM AMI or cloud resource was created.
[Cleanup verification](cleanup.json) found no active build containers belonging
to this ARM checkout.
