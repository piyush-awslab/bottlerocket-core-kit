# Package update and testing scope

Extend piyush-awslab/bottlerocket-core-kit PR #12 with the 14 requested targets. Twelve need source updates. Readline already includes official patches 001 through 006 and aws-otel-collector is already 0.51.0; validate both without empty commits.

Build every target for x86_64 and aarch64. Reuse the retained host-ctr kernel-kit. Build four x86_64 AMIs for aws-k8s-1.37, aws-dev, aws-mantle-1 and aws-ecs-4. The test-only aws-dev image disables encrypted storage for crash capture and includes open-vm-tools and aws-otel-collector. These image settings do not enter the package PR.

Use the adjacent bottlerocket-construct checkout. Run independent tests on separate disposable instances in parallel after checking account, quota and exact image identities. Exercise all 14 requested packages, ephemeral XFS storage and a Kubernetes node join/private-image pull. Native evidence validation, result re-evaluation and resource cleanup audits are required. RDMA discovery/active-port testing has a declared traffic gap; retain PARTIAL if that is the only gap. OTel startup does not prove AWS export. ARM builds do not prove ARM runtime behavior.

Create one unsigned DCO-signed-off commit per changed package. Keep logs and reproducible commands in the separate evidence branch. Update the existing PR with package-specific plain-English explanations and actual log excerpts. Preserve previous testing provenance and limitations.
