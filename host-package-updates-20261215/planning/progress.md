# Current progress

The source archives and existing patches were verified. The retained kernel-kit was republished without a rebuild; its canonical OCI index remains fa68cd92586a7c0cf513d0e4d3a42330ef63d998d08baff599394177144f5d2f. Construct was rebuilt from its clean 4ed8994 checkout and its binary hash is unchanged.

Both architecture build workers are active. The x86_64 worker is on its last package, aws-otel-collector; ARM is building nvme-cli. The first x86_64 attempts exposed four packaging issues, all now addressed in source and queued for independent retries:

- libtss2 4.2.3 is signed by a different listed upstream maintainer. The new key fingerprint and archive signature were verified before replacing the old key.
- iproute 7.3.0 uses a new signing subkey under the existing trusted primary key. The bundled key was refreshed and the archive signature verified.
- nvme-cli 3.3 integrates libnvme3 and adds optional daemons. Packaging now includes its shared library and built-in plugins, and disables unshipped optional daemons. The old external libnvme dependency is removed.
- rdma-core 66.0 installs an additional Broadcom library. The new library is excluded consistently with Bottlerocket's existing EFA-only provider selection. The provider ABI remains 65.

Four isolated x86_64 image configurations are ready. The custom aws-dev image disables encrypted storage for crash capture and adds open-vm-tools and aws-otel-collector. All temporary settings are backed up. Full core-kit and AMI builds will overlap remaining ARM work. Sixteen separate Construct runs will start after exact AMI artifacts are ready.

All sixteen test definitions passed Construct catalog parsing. The extra ephemeral-storage test calls packaged xfs_spaceman info instead of excluded xfs_info; upstream xfs_info delegates to that same command for a mounted filesystem. No expectation was relaxed. Native logs, validation, verdict replay and cleanup audits are planned. RDMA traffic remains an explicit expected PARTIAL coverage gap.

All fourteen x86_64 package builds passed after the recorded retries. Twelve unsigned DCO commits are now local, ending at 83276c3bc. The complete core-kit build is running while ARM finishes. The PR and remote branches are unchanged until testing and cleanup finish. See build receipts for exact timestamps.

All 28 package checks and the complete x86_64 core-kit build passed. All four AMIs built and passed inventory/RPM/disk/kit identity checks. Sixteen Construct runs launched at 02:38 UTC on separate EC2 instances. Final product commit: 83276c3bc. All changes remain local until runtime verification and cleanup finish. The shared Docker wait was traced to draining filesystem writeback; no daemon restart or host tuning was performed.

At runtime, nine standalone Kubernetes-image instances stalled before checks because the selected ECS instance profile lacks ec2:DescribeInstances, required by pluto during startup. Console evidence identified the cause. The exact nine run-owned instances were switched to the existing EKS node profile and rebooted before any checks started; no shared IAM policy was changed. All nine then began their checks. Recovery commands and receipts are in evidence/profile-recovery.

The initial NVMe run failed only its JSON parse: nvme-cli 3.3 warns on stderr for deprecated id-ctrl, while Construct host execution merges stderr into stdout. Exact upstream source confirms it is stderr; ghostdog captures stdout separately. A separate run uses current id ctrl/id ns syntax with unchanged assertions and adds a real ghostdog ebs-device-name check. The original failure and native audits are preserved. No product source change was needed.

The final sixteen test results are fifteen PASS and one declared PARTIAL for RDMA traffic. The NVMe retry passed with current command syntax and the added ghostdog consumer check. The crash test saved a 98,871,274-byte KDUMP file and re-armed capture after reboot. All seventeen attempt records (including the original NVMe failure), native artifact hashes, image identities, schema validations, verdict replays and native cleanup audits passed independent verification. Cloud/image/local cleanup is in progress.

Independent cleanup verified all seventeen instances terminated, no run-tagged storage/network resources, unchanged warm EKS/ECS clusters and baseline EKS access, and removal of all four test AMIs and their snapshots. Temporary variant settings and overwritten ARM source files were restored; the product and variant trees are clean. The run-owned registry and its volume were removed. Evidence and the final PR description are ready for publication.
