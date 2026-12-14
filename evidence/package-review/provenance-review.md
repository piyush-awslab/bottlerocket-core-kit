# Independent provenance script review

No remaining concrete issue was found in the reviewed scripts after the
corrections below. This is a static interface audit; successful builds, AMI
publication and runtime tests require their actual execution receipts.

Reviewed `verify-artifacts.py`, `build-variants.py`, `finish-artifacts.py` and
the four-binary contract in `evidence/construct-preflight/prepare-matrix.py`.
`provenance-review.json` records the exact script hashes and syntax checks.
No package files or parent scripts were changed by the reviewer.

Four findings were corrected and re-read:

- RPM extraction now removes its old target before `cpio` and requires the
  extracted file. A local reproduction confirmed that `cpio` otherwise exits
  successfully while retaining an existing file of the same age.
- The finishing step compares every core-kit lock digest with the published
  canonical OCI index, verifies AWS image metadata, fills all six AMI IDs and
  atomically publishes the readiness receipt.
- AMI names include the combined digest of the exact full OS and optional data
  disk artifacts. This prevents the name-based reuse in
  `tools/pubsys/src/aws/ami/mod.rs:174` from selecting an earlier build.
- AWS variants include kubelet but omit kube-proxy. Image inventories and
  Construct now require the four installed binaries; package extraction still
  retains kube-proxy evidence.

The imported RPM layout and inventory `PackageId` format agree with
`twoliter/embedded/imghelper:1130`. The disk filenames and `PUBLISH_AMI_NAME`
override agree with `twoliter/embedded/Makefile.toml:1331` and `:1363`.
The AMI output is a region-keyed object with `id` and `name` fields.
Core/kernel lock comparisons use the canonical JSON digest calculated by
`tools/oci-cli-wrapper/src/lib.rs:59` and
`twoliter/src/project/lock/image.rs:215`.

All six prepared variant configurations select SDK 0.84.0, core-kit 18.1.1 and
kernel-kit 9.8.2, with both kit registry overrides pointing to localhost:32834.
The pipeline verifies the reused kernel's recorded canonical index digest.
Source paths above are relative to the run's Twoliter checkout.
