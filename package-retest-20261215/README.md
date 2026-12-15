# Package retest: commands and actual output

## Rerun at the final PR head

Source commit: `ccace2a1bd45b6a58355b4db60b540ad0385b82d`. All 28 requested package targets were
checked again after removing the standalone libnvme package. **Kubernetes
conformance was skipped at the user's explicit request.**

The results are **56 successful package build checks** (28 on x86_64 and 28 on
ARM), **21 passing runtime tests**, and **one PARTIAL result for RDMA**. RDMA
device discovery and active-port checks passed; no shipped test program exercises
RDMA data transfer. The 22 runtime tests ran independently in parallel.
ECS was repeated after restoring a missing build-host tool, for 23 total
attempts. The original failed attempt is retained below.

### What was tested

Bottlerocket is the operating system under the containers. The adjacent
`../bottlerocket-construct` checkout supplies the `brtest` program. It launches
temporary EC2 machines from our newly built AMIs (OS images), executes commands
against the host and its container workloads, saves the outputs and exit codes,
checks expectations, and removes its resources.

The complete x86_64 core kit and nine AMIs were rebuilt from this PR head:
Kubernetes 1.32–1.37, aws-dev, aws-ecs-4 and aws-mantle-1. The retained host-ctr
kernel-kit was reused with its digest unchanged. Package build checks used
existing build caches; this is not a claim of 56 clean builds from scratch.
Runtime tests ran on x86_64, not ARM.

The six Kubernetes tests verify node registration, readiness and private ECR
image pulls on the exact tested nodes. The custom aws-dev test image reserves
crash memory, disables encrypted storage for crash capture, and includes
open-vm-tools and the collector for their consumer tests. Those settings are
temporary test inputs, not product changes.

The current NVMe commands (`nvme id ctrl` and `nvme id ns`) avoid the deprecated
alias warning, and ghostdog's legacy binary-output consumer is checked separately.
The striped-storage test uses the shipped `xfs_spaceman -c info` command.
These are the previously validated test corrections.

An initial preparation check incorrectly required Readline in the 1.32 and 1.33
images, although their selected tests do not use it. Both image builds had
succeeded. The driver now checks the packages required by each variant's tests;
the Readline runtime test still runs on 1.37. Both preparation checks were rerun
successfully. [Original receipts and correction](evidence/inventory-check-recovery.json).
No product code or runtime assertion changed for this correction.

After the Kubernetes runs removed their temporary cluster access, follow-up
cleanup queries for four clusters could no longer authenticate. Their original
exit-7 logs are retained. A separate audit temporarily restored owned access
where needed and reused existing access on the other two clusters. It checked
that test workloads and node records belonging to terminated test instances
were gone, and obtained a clean Construct residue result for each cluster.
It then removed only its temporary access and verified the original access
entries were unchanged.
[Supplemental cleanup audit](evidence/supplemental-cleanup/summary.json).

The first ECS attempt failed at ECS Exec with exit 255 because the build host's
tool path lacked the Session Manager plugin. The plugin from the earlier
successful run was restored and its hash and version recorded. The complete,
unchanged ECS test was repeated on the same AMI and passed.
[Original failure](construct/execution/retest-20261215-ecs/result.json) ·
[Tool recovery](construct/execution/ecs-retry-preflight/plugin-recovery.json) ·
[Exact retry command](construct/execution/retry-matrix.json).

Every excerpt below is preceded by the exact recorded command that produced
it. Only selected original output lines are shown; links retain the full output.
Commands labeled `host-sheltie` run on the Bottlerocket host through Construct.
`kubectl-runner` uses Construct's temporary cluster configuration on the build
host; `aws-cli-runner` runs the AWS CLI there.
Construct supplies any fixture files or standard input declared by the test.
Nonzero exits can be expected successes: invalid configurations must fail,
and the healthy collector is deliberately stopped by timeout after ten seconds.

[Initial 22 test-runner commands](construct/execution/matrix.json) ·
[All 56 build commands and completion lines](build-proofs.md) ·
[Package and executable identities](evidence/package-identities.json) ·
[Independent result/hash audit](evidence/runtime-audit.json)

### Package build command examples

nvme-cli, x86_64. [Original output](evidence/build-x86_64/nvme-cli.log).

```sh
cd /home/fedora/Repositories/runs/package-updates-20261214/repos/bottlerocket-core-kit
ARCH=x86_64 PACKAGE=nvme-cli make twoliter build-package -e BUILDSYS_UPSTREAM_SOURCE_FALLBACK=true -e BUILDSYS_JOBS=4
```

```text
[cargo-make] INFO - Build Done in 10.70 seconds.
```

nvme-cli, aarch64. [Original output](evidence/build-aarch64/nvme-cli.log).

```sh
cd /home/fedora/Repositories/runs/package-retest-20261215/arm-core-kit
ARCH=aarch64 PACKAGE=nvme-cli make twoliter build-package -e BUILDSYS_UPSTREAM_SOURCE_FALLBACK=true -e BUILDSYS_JOBS=4
```

```text
[cargo-make] INFO - Build Done in 62.51 seconds.
```


### kubernetes-1.32 1.32.13 (EKS-D 46): PASS

Kubernetes manages the containers on the node. Join the existing EKS cluster, verify the node becomes Ready with the expected kubelet version, and run a new private-ECR probe pod on that exact node. The node and pod identities and executable hashes are checked. **Conformance was skipped at the user's request.**

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `kubelet-version-1-32`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-32/runs/retest-20261215-kubernetes-1-32/artifacts/C010.stdout).

```sh
kubectl-1.32 --request-timeout=60s get node ip-10-1-7-2.us-west-2.compute.internal -o 'jsonpath={.status.nodeInfo.kubeletVersion}'
```

```text
v1.32.13-eks-fad04b7
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-32/runs/retest-20261215-kubernetes-1-32/artifacts/C013.stdout).

```sh
kubectl-1.32 --request-timeout=60s logs brtest-16cd4b74-probe -n brtest-16cd4b74
```

```text
brtest-ok-16cd4b74
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-32/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-32 run kubernetes --ami ami-050cee99ba4dd096b --region us-west-2 --run-id retest-20261215-kubernetes-1-32 --expect kubernetes-1.32=1.32.13 --expect ecr-credential-provider-1.32=1.32.9 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-32
```

```text
verdict: Pass
exit: 0
```

### kubernetes-1.33 1.33.13 (EKS-D 36): PASS

Kubernetes manages the containers on the node. Join the existing EKS cluster, verify the node becomes Ready with the expected kubelet version, and run a new private-ECR probe pod on that exact node. The node and pod identities and executable hashes are checked. **Conformance was skipped at the user's request.**

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `kubelet-version-1-33`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-33/runs/retest-20261215-kubernetes-1-33/artifacts/C010.stdout).

```sh
kubectl-1.33 --request-timeout=60s get node ip-10-1-3-178.us-west-2.compute.internal -o 'jsonpath={.status.nodeInfo.kubeletVersion}'
```

```text
v1.33.13-eks-fad04b7
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-33/runs/retest-20261215-kubernetes-1-33/artifacts/C013.stdout).

```sh
kubectl-1.33 --request-timeout=60s logs brtest-28e8cf1b-probe -n brtest-28e8cf1b
```

```text
brtest-ok-28e8cf1b
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-33/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-33 run kubernetes --ami ami-02d3692d086772a2d --region us-west-2 --run-id retest-20261215-kubernetes-1-33 --expect kubernetes-1.33=1.33.13 --expect ecr-credential-provider-1.33=1.33.5 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-33
```

```text
verdict: Pass
exit: 0
```

### kubernetes-1.34 1.34.12 (EKS-D 27): PASS

Kubernetes manages the containers on the node. Join the existing EKS cluster, verify the node becomes Ready with the expected kubelet version, and run a new private-ECR probe pod on that exact node. The node and pod identities and executable hashes are checked. **Conformance was skipped at the user's request.**

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `kubelet-version-1-34`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-34/runs/retest-20261215-kubernetes-1-34/artifacts/C010.stdout).

```sh
kubectl-1.34 --request-timeout=60s get node ip-10-1-1-29.us-west-2.compute.internal -o 'jsonpath={.status.nodeInfo.kubeletVersion}'
```

```text
v1.34.12-eks-fad04b7
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-34/runs/retest-20261215-kubernetes-1-34/artifacts/C013.stdout).

```sh
kubectl-1.34 --request-timeout=60s logs brtest-89e8e462-probe -n brtest-89e8e462
```

```text
brtest-ok-89e8e462
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-34/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-34 run kubernetes --ami ami-03b91c2008688d3d5 --region us-west-2 --run-id retest-20261215-kubernetes-1-34 --expect kubernetes-1.34=1.34.12 --expect ecr-credential-provider-1.34=1.34.4 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-34
```

```text
verdict: Pass
exit: 0
```

### kubernetes-1.35 1.35.9 (EKS-D 18): PASS

Kubernetes manages the containers on the node. Join the existing EKS cluster, verify the node becomes Ready with the expected kubelet version, and run a new private-ECR probe pod on that exact node. The node and pod identities and executable hashes are checked. **Conformance was skipped at the user's request.**

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `kubelet-version-1-35`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-35/runs/retest-20261215-kubernetes-1-35/artifacts/C010.stdout).

```sh
kubectl-1.35 --request-timeout=60s get node ip-10-1-7-90.us-west-2.compute.internal -o 'jsonpath={.status.nodeInfo.kubeletVersion}'
```

```text
v1.35.9-eks-fad04b7
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-35/runs/retest-20261215-kubernetes-1-35/artifacts/C013.stdout).

```sh
kubectl-1.35 --request-timeout=60s logs brtest-6c149e26-probe -n brtest-6c149e26
```

```text
brtest-ok-6c149e26
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-35/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-35 run kubernetes --ami ami-0ffab138e89f35610 --region us-west-2 --run-id retest-20261215-kubernetes-1-35 --expect kubernetes-1.35=1.35.9 --expect ecr-credential-provider-1.35=1.35.3 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-35
```

```text
verdict: Pass
exit: 0
```

### kubernetes-1.36 1.36.5 (EKS-D 12): PASS

Kubernetes manages the containers on the node. Join the existing EKS cluster, verify the node becomes Ready with the expected kubelet version, and run a new private-ECR probe pod on that exact node. The node and pod identities and executable hashes are checked. **Conformance was skipped at the user's request.**

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `kubelet-version-1-36`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-36/runs/retest-20261215-kubernetes-1-36/artifacts/C010.stdout).

```sh
kubectl-1.36 --request-timeout=60s get node ip-10-1-0-229.us-west-2.compute.internal -o 'jsonpath={.status.nodeInfo.kubeletVersion}'
```

```text
v1.36.5-eks-fad04b7
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-36/runs/retest-20261215-kubernetes-1-36/artifacts/C013.stdout).

```sh
kubectl-1.36 --request-timeout=60s logs brtest-c5bb81c3-probe -n brtest-c5bb81c3
```

```text
brtest-ok-c5bb81c3
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-36/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-36 run kubernetes --ami ami-0b949f1ca3e920fce --region us-west-2 --run-id retest-20261215-kubernetes-1-36 --expect kubernetes-1.36=1.36.5 --expect ecr-credential-provider-1.36=1.36.2 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-36
```

```text
verdict: Pass
exit: 0
```

### kubernetes-1.37 1.37.1 (EKS-D 6): PASS

Kubernetes manages the containers on the node. Join the existing EKS cluster, verify the node becomes Ready with the expected kubelet version, and run a new private-ECR probe pod on that exact node. The node and pod identities and executable hashes are checked. **Conformance was skipped at the user's request.**

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `kubelet-version-1-37`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-37/runs/retest-20261215-kubernetes-1-37/artifacts/C010.stdout).

```sh
kubectl-1.37 --request-timeout=60s get node ip-10-1-12-248.us-west-2.compute.internal -o 'jsonpath={.status.nodeInfo.kubeletVersion}'
```

```text
v1.37.1-eks-fad04b7
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-37/runs/retest-20261215-kubernetes-1-37/artifacts/C013.stdout).

```sh
kubectl-1.37 --request-timeout=60s logs brtest-ecafb4e7-probe -n brtest-ecafb4e7
```

```text
brtest-ok-ecafb4e7
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-37/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-37 run kubernetes --ami ami-01b82234c9b4b21e3 --region us-west-2 --run-id retest-20261215-kubernetes-1-37 --expect kubernetes-1.37=1.37.1 --expect ecr-credential-provider-1.37=1.37.1 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-37
```

```text
verdict: Pass
exit: 0
```

### ecr-credential-provider-1.32 1.32.9: PASS

The credential provider lets the node download container images from private Amazon ECR. Run a new probe pod with imagePullPolicy=Always and no imagePullSecrets, require successful completion on the tested node, and match the provider executable to the built RPM by SHA-256. The passing pull and marker exercise the configured provider.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `ecr-pull`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-32/runs/retest-20261215-kubernetes-1-32/artifacts/C014.stdout).

```sh
kubectl-1.32 --request-timeout=60s get pod brtest-16cd4b74-probe -n brtest-16cd4b74 -o json
```

```text
                "image": "858688938258.dkr.ecr.us-west-2.amazonaws.com/brtest/probe:al2023-minimal-c64f3b683d01",
                "imagePullPolicy": "Always",
        "phase": "Succeeded",
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-32/runs/retest-20261215-kubernetes-1-32/artifacts/C013.stdout).

```sh
kubectl-1.32 --request-timeout=60s logs brtest-16cd4b74-probe -n brtest-16cd4b74
```

```text
brtest-ok-16cd4b74
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-32/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-32 run kubernetes --ami ami-050cee99ba4dd096b --region us-west-2 --run-id retest-20261215-kubernetes-1-32 --expect kubernetes-1.32=1.32.13 --expect ecr-credential-provider-1.32=1.32.9 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-32
```

```text
verdict: Pass
exit: 0
```

### ecr-credential-provider-1.33 1.33.5: PASS

The credential provider lets the node download container images from private Amazon ECR. Run a new probe pod with imagePullPolicy=Always and no imagePullSecrets, require successful completion on the tested node, and match the provider executable to the built RPM by SHA-256. The passing pull and marker exercise the configured provider.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `ecr-pull`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-33/runs/retest-20261215-kubernetes-1-33/artifacts/C014.stdout).

```sh
kubectl-1.33 --request-timeout=60s get pod brtest-28e8cf1b-probe -n brtest-28e8cf1b -o json
```

```text
                "image": "858688938258.dkr.ecr.us-west-2.amazonaws.com/brtest/probe:al2023-minimal-c64f3b683d01",
                "imagePullPolicy": "Always",
        "phase": "Succeeded",
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-33/runs/retest-20261215-kubernetes-1-33/artifacts/C013.stdout).

```sh
kubectl-1.33 --request-timeout=60s logs brtest-28e8cf1b-probe -n brtest-28e8cf1b
```

```text
brtest-ok-28e8cf1b
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-33/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-33 run kubernetes --ami ami-02d3692d086772a2d --region us-west-2 --run-id retest-20261215-kubernetes-1-33 --expect kubernetes-1.33=1.33.13 --expect ecr-credential-provider-1.33=1.33.5 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-33
```

```text
verdict: Pass
exit: 0
```

### ecr-credential-provider-1.34 1.34.4: PASS

The credential provider lets the node download container images from private Amazon ECR. Run a new probe pod with imagePullPolicy=Always and no imagePullSecrets, require successful completion on the tested node, and match the provider executable to the built RPM by SHA-256. The passing pull and marker exercise the configured provider.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `ecr-pull`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-34/runs/retest-20261215-kubernetes-1-34/artifacts/C014.stdout).

```sh
kubectl-1.34 --request-timeout=60s get pod brtest-89e8e462-probe -n brtest-89e8e462 -o json
```

```text
                "image": "858688938258.dkr.ecr.us-west-2.amazonaws.com/brtest/probe:al2023-minimal-c64f3b683d01",
                "imagePullPolicy": "Always",
        "phase": "Succeeded",
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-34/runs/retest-20261215-kubernetes-1-34/artifacts/C013.stdout).

```sh
kubectl-1.34 --request-timeout=60s logs brtest-89e8e462-probe -n brtest-89e8e462
```

```text
brtest-ok-89e8e462
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-34/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-34 run kubernetes --ami ami-03b91c2008688d3d5 --region us-west-2 --run-id retest-20261215-kubernetes-1-34 --expect kubernetes-1.34=1.34.12 --expect ecr-credential-provider-1.34=1.34.4 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-34
```

```text
verdict: Pass
exit: 0
```

### ecr-credential-provider-1.35 1.35.3: PASS

The credential provider lets the node download container images from private Amazon ECR. Run a new probe pod with imagePullPolicy=Always and no imagePullSecrets, require successful completion on the tested node, and match the provider executable to the built RPM by SHA-256. The passing pull and marker exercise the configured provider.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `ecr-pull`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-35/runs/retest-20261215-kubernetes-1-35/artifacts/C014.stdout).

```sh
kubectl-1.35 --request-timeout=60s get pod brtest-6c149e26-probe -n brtest-6c149e26 -o json
```

```text
                "image": "858688938258.dkr.ecr.us-west-2.amazonaws.com/brtest/probe:al2023-minimal-c64f3b683d01",
                "imagePullPolicy": "Always",
        "phase": "Succeeded",
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-35/runs/retest-20261215-kubernetes-1-35/artifacts/C013.stdout).

```sh
kubectl-1.35 --request-timeout=60s logs brtest-6c149e26-probe -n brtest-6c149e26
```

```text
brtest-ok-6c149e26
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-35/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-35 run kubernetes --ami ami-0ffab138e89f35610 --region us-west-2 --run-id retest-20261215-kubernetes-1-35 --expect kubernetes-1.35=1.35.9 --expect ecr-credential-provider-1.35=1.35.3 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-35
```

```text
verdict: Pass
exit: 0
```

### ecr-credential-provider-1.36 1.36.2: PASS

The credential provider lets the node download container images from private Amazon ECR. Run a new probe pod with imagePullPolicy=Always and no imagePullSecrets, require successful completion on the tested node, and match the provider executable to the built RPM by SHA-256. The passing pull and marker exercise the configured provider.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `ecr-pull`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-36/runs/retest-20261215-kubernetes-1-36/artifacts/C014.stdout).

```sh
kubectl-1.36 --request-timeout=60s get pod brtest-c5bb81c3-probe -n brtest-c5bb81c3 -o json
```

```text
                "image": "858688938258.dkr.ecr.us-west-2.amazonaws.com/brtest/probe:al2023-minimal-c64f3b683d01",
                "imagePullPolicy": "Always",
        "phase": "Succeeded",
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-36/runs/retest-20261215-kubernetes-1-36/artifacts/C013.stdout).

```sh
kubectl-1.36 --request-timeout=60s logs brtest-c5bb81c3-probe -n brtest-c5bb81c3
```

```text
brtest-ok-c5bb81c3
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-36/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-36 run kubernetes --ami ami-0b949f1ca3e920fce --region us-west-2 --run-id retest-20261215-kubernetes-1-36 --expect kubernetes-1.36=1.36.5 --expect ecr-credential-provider-1.36=1.36.2 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-36
```

```text
verdict: Pass
exit: 0
```

### ecr-credential-provider-1.37 1.37.1: PASS

The credential provider lets the node download container images from private Amazon ECR. Run a new probe pod with imagePullPolicy=Always and no imagePullSecrets, require successful completion on the tested node, and match the provider executable to the built RPM by SHA-256. The passing pull and marker exercise the configured provider.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `ecr-pull`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-37/runs/retest-20261215-kubernetes-1-37/artifacts/C014.stdout).

```sh
kubectl-1.37 --request-timeout=60s get pod brtest-ecafb4e7-probe -n brtest-ecafb4e7 -o json
```

```text
                "image": "858688938258.dkr.ecr.us-west-2.amazonaws.com/brtest/probe:al2023-minimal-c64f3b683d01",
                "imagePullPolicy": "Always",
        "phase": "Succeeded",
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-37/runs/retest-20261215-kubernetes-1-37/artifacts/C013.stdout).

```sh
kubectl-1.37 --request-timeout=60s logs brtest-ecafb4e7-probe -n brtest-ecafb4e7
```

```text
brtest-ok-ecafb4e7
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-37/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-37 run kubernetes --ami ami-01b82234c9b4b21e3 --region us-west-2 --run-id retest-20261215-kubernetes-1-37 --expect kubernetes-1.37=1.37.1 --expect ecr-credential-provider-1.37=1.37.1 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-37
```

```text
verdict: Pass
exit: 0
```

### aws-signing-helper 1.8.7: PASS

The helper signs data using a certificate and key. Load a disposable RSA test key and certificate, sign the fixed test message with SHA-256, and compare the complete signature with the independent OpenSSL reference in the test fixture. This checks local signing, not an AWS Roles Anywhere credential exchange.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `signing-helper-version`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/signing-helper/runs/retest-20261215-signing-helper/artifacts/C007.stdout).

```sh
aws_signing_helper version
```

```text
1.8.7
```

Construct check `rsa-sha256-signature`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/signing-helper/runs/retest-20261215-signing-helper/artifacts/C008.stdout).

```sh
aws_signing_helper sign-string --private-key /local/brtest/retest-20261215-signing-helper/work/test-key.pem --certificate /local/brtest/retest-20261215-signing-helper/work/test-cert.pem --digest SHA256 --format text
```

```text
5866aba907e8258cbc244aa4110123d41670b326ff4ec365fc2010d0783904972c920f6592b04be3e3b00cea1fb0c86ad672f714737bde05c7559c48632bd6263aeec6de0b9e0f7f37a6471649ef63ff4757eacef6e6ddc59228311f2ddab00f2fa1e5d82a078ac4aef403c143d33da72c77a78a29ff6aee4cc9dc854a4ae62a5e109d236199b28b5ffcad659de6a1771e8165da64759ec1be8f6c64c87b72a2b9712cb7352e845fe6e56a61fab4db0ad7fe65e0f96bcff6a85159656c916521b37ea0cfd04a2a647c4f63b5ddf401d91a4e5ad038a7b39b654f79f0ff39c37e56f996fcaf038340b7fba39a9ea074644b46a17521a243ce7516c489e08e58b6
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-signing-helper/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/signing-helper run aws-signing-helper --ami ami-01b82234c9b4b21e3 --region us-west-2 --run-id retest-20261215-signing-helper --expect aws-signing-helper=1.8.7 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### aws-iam-authenticator 0.7.25: PASS

The authenticator participates in the AWS node authentication path. All six Kubernetes-minor tests require the new node to register and become Ready, then run a probe pod. Each checks the installed authenticator against the exact built executable. The excerpt below comes from the 1.32 run; all six results are linked in the matrix.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `aws-iam-authenticator-artifact-0`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/kubernetes-1-32/runs/retest-20261215-kubernetes-1-32/artifacts/C021.stdout).

```sh
sha256sum /usr/bin/aws-iam-authenticator
```

```text
9af4176bf5ff7b2e88cb7fac0aeabd64b0152f06aad89831e8d720b352166d7b  /usr/bin/aws-iam-authenticator
```

Construct check `pod-log`, context `kubectl-runner`, expected exit 0. [Original output](construct/lanes/kubernetes-1-32/runs/retest-20261215-kubernetes-1-32/artifacts/C013.stdout).

```sh
kubectl-1.32 --request-timeout=60s logs brtest-16cd4b74-probe -n brtest-16cd4b74
```

```text
brtest-ok-16cd4b74
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kubernetes-1-32/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kubernetes-1-32 run kubernetes --ami ami-050cee99ba4dd096b --region us-west-2 --run-id retest-20261215-kubernetes-1-32 --expect kubernetes-1.32=1.32.13 --expect ecr-credential-provider-1.32=1.32.9 --expect aws-iam-authenticator=0.7.25 --expect aws-signing-helper=1.8.7 --cluster construct-warm-1-32
```

```text
verdict: Pass
exit: 0
```

### libffi 3.8.3: PASS

Helps a program call functions supplied by another software library. Start vmware-toolbox-cmd and ask the operating system to resolve all library functions immediately. Record which library supplies those functions. Check that its GObject dependency finds the required ffi functions in the new host libffi. The program is expected to refuse normal operation on EC2 because it is not a VMware virtual machine.

The library loads and supplies the functions needed by a real dependent program. This is a compatibility check; it does not exercise every supported function-call type or prove VMware operation.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `bind`, context `host-sheltie`, expected exit 1. [Original output](construct/lanes/libffi/runs/retest-20261215-libffi/artifacts/C005.stdout).

```sh
env LD_BIND_NOW=1 LD_DEBUG=bindings LD_DEBUG_OUTPUT=/local/brtest/retest-20261215-libffi/work/ld/b vmware-toolbox-cmd -v
```

```text
vmware-toolbox-cmd must be run inside a virtual machine.
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-libffi/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/libffi run libffi --ami ami-01048391cf9bda61f --region us-west-2 --run-id retest-20261215-libffi --expect libffi=3.8.3 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### libinih 63: PASS

Reads INI text configuration files for programs such as the XFS filesystem formatter. Give mkfs.xfs a valid INI file that disables the reflink file-copy feature and check both successful parsing and the resulting setting. Capture loader bindings to the new libinih. Then give it an unknown option and require a clear line-2 parsing error.

A real consumer accepts valid configuration, applies it and rejects invalid configuration. All disk operations use a disposable loop device.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `mkfs-good-config`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/libinih/runs/retest-20261215-libinih/artifacts/C010.stdout).

```sh
env LD_BIND_NOW=1 LD_DEBUG=bindings LD_DEBUG_OUTPUT=/local/brtest/retest-20261215-libinih/work/ld-mkfs/b /usr/sbin/mkfs.xfs -f -c options=/local/brtest/retest-20261215-libinih/work/good.conf /dev/loop0
```

```text
Parameters parsed from config file /local/brtest/retest-20261215-libinih/work/good.conf successfully
```

Construct check `mkfs-bad-config`, context `host-sheltie`, expected exit 1. [Original output](construct/lanes/libinih/runs/retest-20261215-libinih/artifacts/C013.stdout).

```sh
/usr/sbin/mkfs.xfs -f -c options=/local/brtest/retest-20261215-libinih/work/bad.conf /dev/loop0
```

```text
/local/brtest/retest-20261215-libinih/work/bad.conf: Unrecognised input on line 2. Aborting.
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-libinih/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/libinih run libinih --ami ami-01b82234c9b4b21e3 --region us-west-2 --run-id retest-20261215-libinih --expect libinih=63 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### libtss2 4.2.3: PASS

Provides the libraries used to communicate with a TPM, the machine security device. Use tpm2_getcap on a NitroTPM-enabled aws-mantle-1 instance to read fixed TPM properties. Capture dynamic-loader bindings to verify that the host ESYS, SYS, MU, RC, TCTI loader and device libraries are used.

The updated libraries load together and complete a TPM query on the EC2 instance. Key sealing and every TPM command are outside this test.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `getcap`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/libtss2/runs/retest-20261215-libtss2/artifacts/C005.stdout).

```sh
env LD_BIND_NOW=1 LD_DEBUG=bindings LD_DEBUG_OUTPUT=/local/brtest/retest-20261215-libtss2/work/ld/b tpm2_getcap -T device:/dev/tpmrm0 properties-fixed
```

```text
TPM2_PT_MANUFACTURER:
  raw: 0x414D5A4E
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-libtss2/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/libtss2 run libtss2 --ami ami-0b4664d988ff2fb06 --region us-west-2 --run-id retest-20261215-libtss2 --expect libtss2=4.2.3 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### readline 8.3.6: PASS

Provides interactive command-line input for programs such as the nft firewall tool. Feed create and delete commands through nft interactive mode. Check that the temporary table appears and disappears, and use loader output to confirm nft used the host Readline library.

Interactive command processing works with Readline 8.3 plus upstream patches 001 through 006. Those patches were already present; RPM inventory correctly continues to say 8.3. The unchanged package definition applies upstream patches 001–006.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `interactive-add`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/readline/runs/retest-20261215-readline/artifacts/C006.stdout).

```sh
env LD_BIND_NOW=1 LD_DEBUG=bindings LD_DEBUG_OUTPUT=/local/brtest/retest-20261215-readline/work/ld-nft/b TERM=dumb /usr/sbin/nft -i
```

```text
nft> add table inet brtest_81c3d581
```

Construct check `interactive-delete`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/readline/runs/retest-20261215-readline/artifacts/C009.stdout).

```sh
env TERM=dumb /usr/sbin/nft -i
```

```text
nft> delete table inet brtest_81c3d581
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-readline/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/readline run readline --ami ami-01b82234c9b4b21e3 --region us-west-2 --run-id retest-20261215-readline --expect readline=8.3 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### ethtool 7.2: PASS

Reads information about the network adapter and its driver. Query the real EC2 network adapter for its ENA driver, hardware offload settings and receive counters. Check that the executable reports 7.2.

The updated tool can communicate with the running network driver and read operational data. This does not measure network throughput.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `driver-info`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/ethtool/runs/retest-20261215-ethtool/artifacts/C004.stdout).

```sh
ethtool -i eth0
```

```text
driver: ena
```

Construct check `version`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/ethtool/runs/retest-20261215-ethtool/artifacts/C007.stdout).

```sh
ethtool --version
```

```text
ethtool version 7.2
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-ethtool/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/ethtool run ethtool --ami ami-01b82234c9b4b21e3 --region us-west-2 --run-id retest-20261215-ethtool --expect ethtool=7.2 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### iproute 7.3.0: PASS

Configures Linux network interfaces and addresses and inspects network connections. Create a disposable virtual interface, assign a test-only address and bring it up. Read the address back, inspect its traffic queue, create an isolated network namespace and inspect its loopback interface. Inspect the time service socket, then delete the test interface and namespace and verify removal.

Basic configuration, inspection and cleanup work against the running kernel. No production interface is reconfigured.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `version`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/iproute/runs/retest-20261215-iproute/artifacts/C017.stdout).

```sh
ip -V
```

```text
ip utility, iproute2-7.3.0
```

Construct check `qdisc`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/iproute/runs/retest-20261215-iproute/artifacts/C010.stdout).

```sh
tc qdisc show dev brtdf986c
```

```text
qdisc noqueue 0: root refcnt 2 
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-iproute/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/iproute run iproute --ami ami-01b82234c9b4b21e3 --region us-west-2 --run-id retest-20261215-iproute --expect iproute=7.3.0 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### kmod 34.4: PASS

Loads and inspects kernel modules, which add drivers and other kernel functions. Load the dummy networking module, find it in the loaded-module list, and check its name and installed file path. Check the kmod version.

The updated module tools work with the reused host-ctr kernel and its modules. The fixture is removed during cleanup.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `modinfo-name`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/kmod/runs/retest-20261215-kmod/artifacts/C007.stdout).

```sh
modinfo -F name dummy
```

```text
dummy
```

Construct check `version`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/kmod/runs/retest-20261215-kmod/artifacts/C009.stdout).

```sh
kmod --version
```

```text
kmod version 34.4
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kmod/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kmod run kmod --ami ami-01b82234c9b4b21e3 --region us-west-2 --run-id retest-20261215-kmod --expect kmod=34.4 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### makedumpfile 1.8.0: PASS

Saves a compact memory dump after a kernel crash so a failure can be investigated. Boot a disposable aws-dev machine with reserved crash memory and unencrypted test storage. Confirm the crash-capture kernel is loaded, deliberately crash only that machine, and wait for it to reboot. Verify a dump larger than 1 MB, its KDUMP header, saved crash messages and re-armed crash capture.

The new executable participates in an actual crash-and-recovery cycle. This test uses a custom image because the crash kernel cannot unlock the normal encrypted data partition; it does not prove crash capture on encrypted variants.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `makedumpfile-version`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/kdump/runs/retest-20261215-kdump/artifacts/C012.stdout).

```sh
makedumpfile -v
```

```text
makedumpfile: version 1.8.0 (released on 27 Oct 2026)
```

Construct check `vmcore-size`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/kdump/runs/retest-20261215-kdump/artifacts/C026.stdout).

```sh
stat -c %s /var/log/kdump/vmcore.dump
```

```text
86838215
```

Construct check `vmcore-header`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/kdump/runs/retest-20261215-kdump/artifacts/C027.stdout).

```sh
head -c 8 /var/log/kdump/vmcore.dump
```

```text
KDUMP   
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-kdump/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/kdump run kdump --ami ami-01048391cf9bda61f --region us-west-2 --run-id retest-20261215-kdump --expect makedumpfile=1.8.0 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### nvme-cli 3.3: PASS

Inspects NVMe storage devices, including EC2 EBS disks. List the attached EBS devices, send controller-identification and namespace-identification commands to the real device, and read its model and capacity fields. Check Bottlerocket's ghostdog helper can still read the EBS device name using the legacy binary-output command. Verify the CLI and its newly integrated library match the built package.

The major-version update can discover and query the boot storage through its integrated libnvme3. The commands are read-only; formatting, firmware updates and NVMe-over-Fabrics are outside this test.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `version`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/nvme-cli/runs/retest-20261215-nvme-cli/artifacts/C007.stdout).

```sh
nvme --version
```

```text
nvme version 3.3 (git 3.3)
libnvme version 3.3 (git 3.3)
```

Construct check `id-ns`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/nvme-cli/runs/retest-20261215-nvme-cli/artifacts/C006.stdout).

```sh
nvme id ns /dev/nvme0n1
```

```text
nsze     : 0x400000
```

Construct check `ghostdog-device-name`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/nvme-cli/runs/retest-20261215-nvme-cli/artifacts/C008.stdout).

```sh
ghostdog ebs-device-name /dev/nvme0n1
```

```text
XVD_DEVICE_NAME=xvda
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-nvme-cli/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/nvme-cli run nvme-cli --ami ami-01b82234c9b4b21e3 --region us-west-2 --run-id retest-20261215-nvme-cli --expect nvme-cli=3.3 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### strace 7.3: PASS

Records the system calls that a program makes to the kernel. Trace a successful program launch and verify the recorded execve call. Trace an intentionally failing ls command and check that strace preserves its exit code of 2.

Tracing and child-process exit-code handling both work. The intentional failure is a passing negative test.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `version`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/strace/runs/retest-20261215-strace/artifacts/C005.stdout).

```sh
strace -V
```

```text
strace -- version 7.3
```

Construct check `trace-file`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/strace/runs/retest-20261215-strace/artifacts/C007.stdout).

```sh
cat /local/brtest/retest-20261215-strace/work/t
```

```text
2724  execve("/usr/bin/true", ["true"], 0x7ffc4659d858 /* 6 vars */) = 0
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-strace/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/strace run strace --ami ami-01048391cf9bda61f --region us-west-2 --run-id retest-20261215-strace --expect strace=7.3 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### xfsprogs 7.3.0: PASS

Creates, inspects and checks XFS filesystems, the format Bottlerocket uses for local data. Create a filesystem on an owned 512 MiB virtual disk backed by a temporary file. Read its label and block count, mount it, write and flush 1 MiB, read back the file size and filesystem geometry, unmount it and run a read-only repair check. A separate integration test builds striped storage from two local NVMe disks and checks that container and Kubernetes data directories use it.

Formatting, mounted I/O, metadata inspection and consistency checking work. The extra storage test checks Bottlerocket bootstrap integration; these are functional tests, not a storage benchmark.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `version`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/xfsprogs/runs/retest-20261215-xfsprogs/artifacts/C009.stdout).

```sh
mkfs.xfs -V
```

```text
mkfs.xfs version 7.3.0
```

Construct check `io-write`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/xfsprogs/runs/retest-20261215-xfsprogs/artifacts/C012.stdout).

```sh
xfs_io -f -c 'pwrite -S 0x62 0 1m' -c fsync /local/brtest/retest-20261215-xfsprogs/work/mnt/brtest
```

```text
wrote 1048576/1048576 bytes at offset 0
```

Construct check `repair-check`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/xfsprogs/runs/retest-20261215-xfsprogs/artifacts/C016.stdout).

```sh
xfs_repair -n /dev/loop0
```

```text
No modify flag set, skipping filesystem flush and exiting.
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-xfsprogs/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/xfsprogs run xfsprogs --ami ami-01b82234c9b4b21e3 --region us-west-2 --run-id retest-20261215-xfsprogs --expect xfsprogs=7.3.0 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### rdma-core 66.0: PARTIAL

Provides libraries and tools for adapters that can transfer data directly between computers' memory. The test uses an AWS Elastic Fabric Adapter, or EFA. Launch an EFA-capable instance, enumerate the device through libibverbs, query its Amazon vendor ID and active port, and check the RDMA link state through the kernel interface.

Device discovery and active-port queries work through the EFA provider. Construct declares the result PARTIAL because Bottlerocket does not ship an RDMA traffic generator; no data transfer between RDMA peers is claimed.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `devinfo`, context `host-sheltie`, expected exit 0. [Original output](construct/lanes/rdma-core/runs/retest-20261215-rdma-core/artifacts/C005.stdout).

```sh
ibv_devinfo -v
```

```text
	vendor_id:			0x1d0f
			state:			PORT_ACTIVE (4)
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-rdma-core/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/rdma-core run rdma-core --ami ami-01b82234c9b4b21e3 --region us-west-2 --run-id retest-20261215-rdma-core --expect rdma-core=66.0 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Partial
exit: 3
```

### ecs-agent 1.108.3: PASS

Registers the machine with Amazon ECS and starts and manages its container tasks. Boot the updated ECS image, verify its exact EC2 instance registers, and run a bridge-network task that exits successfully. Execute a command inside a running task with ECS Exec. Run an awsvpc task, check its attached network interface and successful metadata access, and verify Docker and docker-init behavior.

Registration, task execution, remote command execution and both tested network modes work. Account-wide ENI trunking and the internal MACIS suite are not covered.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `ecs-exec`, context `aws-cli-runner`, expected exit 0. [Original output](construct/lanes/ecs-retry1/runs/retest-20261215-ecs-retry1/artifacts/C009.stdout).

```sh
aws ecs execute-command --cluster construct-ecs-warm --task arn:aws:ecs:us-west-2:858688938258:task/construct-ecs-warm/f11a2bdaf58d4a97a30a39ce837d9775 --interactive --command 'sh -c '"'"'echo brtest-exec-$(echo 3c4a74d0)'"'"'' --region us-west-2 --output json --no-cli-pager
```

```text
brtest-exec-3c4a74d0
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-ecs-retry1/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/ecs-retry1 run ecs --ami ami-03a26adce426a093b --region us-west-2 --run-id retest-20261215-ecs-retry1 --expect ecs-agent=1.108.3 --cluster construct-ecs-warm --instance-profile construct-ecs-node
```

```text
verdict: Pass
exit: 0
```

### aws-otel-collector 0.51.0: PASS

Receives and forwards application telemetry such as traces and metrics. Start the already-current 0.51.0 collector with a local input for trace data and a debug output. Require its ready message and keep it running until a 10-second timeout. Give it an invalid output plugin and require startup to fail. Match the executable bytes to the 0.51.0 RPM.

The collector starts with a valid pipeline and rejects an invalid one. This does not test telemetry delivery to an AWS backend. Its existing build reports latest at startup rather than 0.51.0; RPM identity and byte checks establish the tested version.

Build checks: x86_64 and ARM PASS. Runtime: x86_64.

Construct check `run`, context `host-sheltie`, expected exit 124. [Original output](construct/lanes/aws-otel-collector/runs/retest-20261215-aws-otel-collector/artifacts/C009.stdout).

```sh
timeout 10 env RUN_IN_CONTAINER=True aws-otel-collector --config=/local/brtest/retest-20261215-aws-otel-collector/work/otel.yaml
```

```text
2026-12-15T05:00:27.001Z	info	service@v0.158.0/service.go:282	Everything is ready. Begin running and processing data.	{"resource": {"service.instance.id": "977de4f6-7946-4ef2-8a26-bdf9325db102", "service.name": "aws-otel-collector", "service.version": "latest"}}
```

Construct check `rejects`, context `host-sheltie`, expected exit 1. [Original output](construct/lanes/aws-otel-collector/runs/retest-20261215-aws-otel-collector/artifacts/C008.stdout).

```sh
timeout 10 env RUN_IN_CONTAINER=True aws-otel-collector --config=/local/brtest/retest-20261215-aws-otel-collector/work/bad.yaml
```

```text
'exporters' unknown type: "brtestnone" for id: "brtestnone" (valid values: [awsxray awsemf otlp_grpc loadbalancing signalfx load_balancing datadog logzio prometheusremotewrite otlp otlphttp awscloudwatchlogs prometheus_remote_write prometheus file kafka debug otlp_http])
```

Exact test-runner command, executed on the build host. [Original output](construct/execution/retest-20261215-aws-otel-collector/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/aws-otel-collector run aws-otel-collector --ami ami-01048391cf9bda61f --region us-west-2 --run-id retest-20261215-aws-otel-collector --expect aws-otel-collector=0.51.0 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```

### Extra storage integration check

Construct assembled two disposable local NVMe devices into a striped XFS
filesystem and checked the containerd/kubelet storage mounts and API listing.
This is a functional integration test, not a throughput measurement.

Extra striped-storage integration test. [Original output](construct/execution/retest-20261215-ephemeral-storage/run.stdout).

```sh
/home/fedora/Repositories/bottlerocket-construct/target/release/brtest --repo /home/fedora/Repositories/runs/package-retest-20261215/construct/lanes/ephemeral-storage run ephemeral-storage --ami ami-01b82234c9b4b21e3 --region us-west-2 --run-id retest-20261215-ephemeral-storage --expect xfsprogs=7.3.0 --instance-profile eks-78d09f7a-43bf-9bf6-99d1-f0a27ffeffc5
```

```text
verdict: Pass
exit: 0
```


### Evidence and cleanup

Construct's evidence-schema validation and independent verdict calculation
passed for every run. Every referenced artifact hash and selected host
executable/library hash matched the saved build identity. Each running instance
used its assigned new AMI. The AMI inventories exclude standalone libnvme;
nvme-cli includes its integrated libnvme3 library.

All 23 test instances were terminated. The nine test AMIs and their snapshots
were removed, and no run-tagged network or storage resources remained. The six
warm EKS clusters and warm ECS cluster were preserved, with baseline access
entries unchanged. Temporary build configuration and the run-owned local
registry were removed. These AMI IDs are historical test identities and are
no longer launchable.

[Cloud cleanup](evidence/cleanup/cloud-complete.json) ·
[Local cleanup](evidence/cleanup/complete.json) ·
[Final result summary](evidence/runtime-complete.json)

The existing earlier evidence remains immutable. It includes the prior NVMe
warning failure and its successful retry, and the older Kubernetes conformance
results. Those conformance results are not results from this rerun.
