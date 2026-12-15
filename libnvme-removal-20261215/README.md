# Standalone libnvme removal

Source commit: `ccace2a1bd45b6a58355b4db60b540ad0385b82d` (unsigned, with DCO sign-off).

`nvme-cli` 3.3 already packages its integrated `libnvme3.so.1` library. This
follow-up deletes the obsolete standalone libnvme package, removes it from the
workspace and core-kit dependency lists, and regenerates the Cargo lockfile.
No executable or library source changes in this follow-up.

## Checks run

- `cargo metadata --offline --locked --format-version 1` resolves the package
  graph without standalone libnvme.
- `make build ARCH=x86_64 UPSTREAM_SOURCE_FALLBACK=true` succeeds using the
  checkout's pinned SDK 0.84.0 and Twoliter 0.28.0.
- `python3 verify.py` checks all 432 RPMs in the rebuilt kit. None is the old
  libnvme package or requires its package name or old shared libraries.
- The OCI kit archive contains exactly those audited RPMs, with matching hashes.
- The nvme-cli RPM still contains the command and libnvme3 shared library. Its
  SHA-256 equals the RPM used in the previously passing Construct NVMe test:
  `396afce0d43c49193049cfa01cebfeb64a6ce61d8f1c89ef68a26895b5b40e4f`.
- All four previously tested AMI inventories already omitted standalone libnvme
  and contained that exact nvme-cli RPM.

The build ran against the preceding commit plus the saved `removal.patch`,
before committing those exact changes. The kit archive therefore includes
`83276c3b-dirty` in its filename. `source-before-build.json`,
`source-commit.json`, and the patch bind the build to the committed change.

## Actual check output

```text
PASS: locked offline Cargo dependency graph excludes standalone libnvme
PASS: rebuilt kit contains 432 RPMs and no standalone libnvme RPM
PASS: no rebuilt-kit RPM requires standalone libnvme or its old shared libraries
PASS: nvme-cli RPM still ships nvme and libnvme3.so.1.0.0
PASS: nvme-cli RPM SHA-256 matches the previously Construct-tested RPM
396afce0d43c49193049cfa01cebfeb64a6ce61d8f1c89ef68a26895b5b40e4f
PASS: all four previously tested image inventories already omit standalone libnvme
PASS: packaged OCI kit contains exactly the audited RPMs, with matching SHA-256 hashes
```

## Scope of reused runtime evidence

No new AMI or cloud test was run for this deletion. It removes an unused package
from the kit's available packages; the earlier images already excluded it.
The matching RPM hash establishes that the tested nvme command and integrated
library are unchanged. The earlier Construct run checked EBS device listing,
controller and namespace identification, and the ghostdog device-name helper.
Its original source/image identity remains unchanged in the prior evidence.

The follow-up kit build was x86_64 only. The previous nvme-cli package builds
covered both x86_64 and ARM; this follow-up does not claim an ARM kit rebuild.

Prior runtime evidence:
https://github.com/piyush-awslab/bottlerocket-core-kit/blob/71cc7dd20d5040acc8ee70b5975648e0c3a5aaf1/host-package-updates-20261215/README.md

`kit-build.log` and `kit-build.json` retain the build output and exit code.
`verification.json` contains every RPM's dependencies and SHA-256, the final OCI
archive fingerprint, and the original image-inventory identities. `verify.py`
is the reproducible local artifact check (paths identify this workspace).
