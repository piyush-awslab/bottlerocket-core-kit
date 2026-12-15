# Retest at ccace2a1b

User requested all tests again and exact commands before all proof excerpts.

- Re-run 28 package build targets for x86_64 and aarch64 in isolated checkouts.
- Build/publish current core-kit locally. Reuse retained host-ctr kernel-kit unchanged.
- Build nine fresh AMIs: Kubernetes 1.32–1.37, aws-dev, aws-ecs-4, aws-mantle-1.
- Run 22 independent Construct lanes: six Kubernetes smoke/private ECR pulls,
  no conformance (explicit user exclusion), signing helper, fourteen host/AWS tests, ephemeral storage.
- Use corrected current NVMe commands with ghostdog check and correct EKS profile.
- Audit actual source/kit/image/package/host hashes, verdicts and cleanup.
- Publish immutable evidence; update PR #12 with commands before outputs.
- Remove only this run's cloud resources and local registry; retain original logs.

No product code changes planned. Source and evidence commits remain unsigned.
