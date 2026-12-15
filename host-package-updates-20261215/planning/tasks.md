# Verification tasks

- [x] Recover current PR, base, test checkout, retained kernel and previous evidence.
- [x] Verify upstream archives and SHA-512; apply existing patches; inspect ECS submodule pins and NVMe packaging changes.
- [x] Build all 14 packages on both architectures. Check each receipt exit code and RPM identity.
- [x] Preflight AWS and build Construct from clean pinned source.
- [x] Commit twelve package updates without GPG signatures; build/publish complete core kit.
- [x] Re-publish retained kernel and verify unchanged digests.
- [x] Build four AMIs; bind RPM checksums to image inventories and disk hashes.
- [x] Run package tests plus ephemeral storage and Kubernetes baseline in parallel.
- [x] Validate evidence, re-evaluate verdicts, and audit cleanup independently.
- [x] Remove owned AMIs/snapshots/registry; restore temporary configuration and ARM source bytes.
- [ ] Publish detailed evidence and update PR #12; verify remote commits/body.
