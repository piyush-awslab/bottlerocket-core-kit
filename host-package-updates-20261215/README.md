# System and AWS package testing

This extension to PR #12 updates twelve packages and validates two targets
already in the synchronized base. Readline already has upstream patches
001 through 006 on version 8.3; aws-otel-collector is already 0.51.0.
The source commit tested here is `83276c3bccdd9c49218a2c0faf9770860e221a1b`. The twelve new commits are
unsigned and include DCO sign-off.

## What bottlerocket-construct does

Bottlerocket is the operating system under the containers. Its host tools
cannot be tested merely by installing them on an ordinary development laptop.
`bottlerocket-construct` is the adjacent test project used here. Its `brtest`
program starts temporary EC2 machines from our newly built Amazon Machine
Images, or AMIs. It runs the specified commands on those machines, records
their output and exit codes, evaluates the expectations, and removes the
test resources. Sixteen independent tests started in parallel, one per machine.
The NVMe test needed a separate retry on a seventeenth machine, as explained below.

A passing compile means the package can be built for that processor.
A passing runtime check means the stated operation worked on the running OS.
These results are separate. All fourteen targets built for x86_64 and aarch64.
Runtime testing used x86_64. This report does not claim ARM runtime coverage.

The runner was built from clean Construct commit
`4ed89947671803413b24ba98b0d4093cd5a6d849`.
Its [build receipt](evidence/preflight/construct.json) identifies the executable.
The [initial test matrix](construct/execution/matrix.json) and
[NVMe retry](construct/execution/retry-matrix.json) record the actual commands.
The [independent audit](evidence/runtime-audit.json) checks the recorded results,
file hashes, image identities and cleanup receipts.

## Results

| Package | Requested version | Builds, x86_64 / ARM | Runtime |
| --- | --- | --- | --- |
| ethtool | 7.2 | PASS / PASS | PASS |
| iproute | 7.3.0 | PASS / PASS | PASS |
| kmod | 34.4 | PASS / PASS | PASS |
| makedumpfile | 1.8.0 | PASS / PASS | PASS |
| nvme-cli | 3.3 | PASS / PASS | PASS |
| strace | 7.3 | PASS / PASS | PASS |
| xfsprogs | 7.3.0 | PASS / PASS | PASS |
| libtss2 | 4.2.3 | PASS / PASS | PASS |
| readline | 8.3.6 | PASS / PASS | PASS |
| libffi | 3.8.3 | PASS / PASS | PASS |
| libinih | 63 | PASS / PASS | PASS |
| rdma-core | 66.0 | PASS / PASS | PARTIAL |
| ecs-agent | 1.108.3 | PASS / PASS | PASS |
| aws-otel-collector | 0.51.0 | PASS / PASS | PASS |

The final results are fifteen PASS and one PARTIAL. The RDMA run is PARTIAL solely because it cannot
exercise RDMA data transfer with the tools Bottlerocket ships. Its device and
active-port checks passed. The sixteen runs include an additional striped
storage integration test and a Kubernetes node-join/private-image-pull test.
Their [full results](evidence/runtime-audit.json) are separate from the package
checks below. This new image was not subjected to full Kubernetes conformance.
Earlier conformance results remain evidence for the earlier dated images.

Some passing tests intentionally expect an error. Invalid INI and collector
configuration must be rejected. A traced failing command must keep its failure
code. The collector's valid pipeline runs until a ten-second timeout stops it,
so exit 124 is expected. Read the check's expectation before interpreting a
nonzero command exit code.

## Which images and files were tested

| Variant | Purpose | Test AMI |
| --- | --- | --- |
| aws-mantle-1 | TPM-backed security-library checks | `ami-0b5dcfbfa9dc43a73` |
| aws-k8s-1.37 | Network and storage tools; Kubernetes node and image-pull check | `ami-0393748551873fc42` |
| aws-ecs-4 | ECS registration and container tasks | `ami-02f42bad6d260b12a` |
| aws-dev | Crash capture, tracing, library consumer and collector startup | `ami-0c1d6a95bdebee438` |

The complete x86_64 core kit built and was published to a temporary local
registry. The retained host-ctr kernel-kit 9.8.2 was republished without a
rebuild; its [digest is unchanged](evidence/kernel-reuse.json).
The four image builds used SDK 0.84.0 through temporary test configuration.
The custom aws-dev image adds open-vm-tools for the libffi consumer test and
aws-otel-collector for its startup test. It disables encrypted storage so
the crash kernel can save a dump. These image customizations are test inputs
and are not part of the package PR.

[Package identities](evidence/package-identities.json) record RPM versions,
processor types, RPM hashes and host executable/library hashes. Image
inventories and resolved kit digests are in [variant evidence](evidence/variants).
Selected executables or libraries from every targeted package were compared
on the running machine with the bytes extracted from the built RPM.
The matching hashes identify the exact files that each test ran.

## Build verification and packaging fixes

The [28 package build receipts](evidence/package-builds-final.json) contain the
commands, architecture, timestamps and exit status. Original attempts and
retries are retained separately. Downloaded archives were checked against
the new SHA-512 values, and existing patches applied. Packages with upstream
signatures verified those signatures during their successful builds.

The build checks caught and resolved release-specific packaging changes.
libtss2 uses another listed upstream maintainer's signing key. iproute uses
a new signing subkey under its existing primary key. nvme-cli 3.3 integrates
libnvme3, so its package now ships that library, keeps plugins built into the
CLI and omits optional service files. rdma-core adds a Broadcom library;
it is excluded consistently with the existing EFA-only provider selection.
The [source delta](evidence/source/change.patch) and
[unsigned commit audit](evidence/source/final-git-audit.json) show the final change.

The extra ephemeral-storage test substitutes `xfs_spaceman -c info` for
`xfs_info`, which Bottlerocket excludes. Upstream's xfs_info script calls that
same packaged command for mounted filesystems. The stripe expectations remain
unchanged. The captured test definition records this adjustment.

Nine standalone Kubernetes-image machines initially used the ECS instance
profile. Boot logs showed that it lacked `ec2:DescribeInstances`, which the
image needs during startup. Before their checks began, those nine disposable
machines were switched to the existing EKS node profile and rebooted.
No shared IAM policy was changed. The [recovery record](evidence/profile-recovery/complete.json)
and its adjacent API receipts preserve the original setup and the correction;
the launch commands in the matrix retain their original arguments.

The first NVMe run failed its JSON check because the legacy `id-ctrl` alias
emits a deprecation warning. The release writes that warning to stderr;
Construct's `apiclient exec` transport merges stderr into stdout. The retry
uses `nvme id ctrl` and `nvme id ns`, keeping the same JSON/model and capacity
expectations. It also checks `ghostdog ebs-device-name`, Bottlerocket's real
consumer of the legacy binary-output command. That check verifies existing
device-name discovery still works. The [original failed result](construct/execution/host-20261215-nvme-cli/result.json),
[source investigation](evidence/nvme-command-investigation.json), and
[all seventeen attempt audits](evidence/runtime-attempts-audit.json) are retained.
No product change was needed for this test adaptation.

## ethtool 7.2

Reads information about the network adapter and its driver.

Query the real EC2 network adapter for its ENA driver, hardware offload settings and receive counters. Check that the executable reports 7.2.

The updated tool can communicate with the running network driver and read operational data. This does not measure network throughput.

Both architecture builds passed. Runtime result: **PASS** on `aws-k8s-1.37`, instance `i-0b4ed563537b14350`.

Selected unchanged lines from [driver-info](construct/lanes/ethtool/runs/host-20261215-ethtool/artifacts/C004.stdout), [version](construct/lanes/ethtool/runs/host-20261215-ethtool/artifacts/C007.stdout), [run result](construct/execution/host-20261215-ethtool/run.stdout):

```text
driver: ena
ethtool version 7.2
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/ethtool/runs/host-20261215-ethtool/testing-done.md) · [Native evidence](construct/lanes/ethtool/runs/host-20261215-ethtool/evidence.json)

## iproute 7.3.0

Configures Linux network interfaces and addresses and inspects network connections.

Create a disposable virtual interface, assign a test-only address and bring it up. Read the address back, inspect its traffic queue, create an isolated network namespace and inspect its loopback interface. Inspect the time service socket, then delete the test interface and namespace and verify removal.

Basic configuration, inspection and cleanup work against the running kernel. No production interface is reconfigured.

Both architecture builds passed. Runtime result: **PASS** on `aws-k8s-1.37`, instance `i-0c32f8e02c12d21d1`.

Selected unchanged lines from [version](construct/lanes/iproute/runs/host-20261215-iproute/artifacts/C017.stdout), [qdisc](construct/lanes/iproute/runs/host-20261215-iproute/artifacts/C010.stdout), [run result](construct/execution/host-20261215-iproute/run.stdout):

```text
ip utility, iproute2-7.3.0
qdisc noqueue 0: root refcnt 2 
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/iproute/runs/host-20261215-iproute/testing-done.md) · [Native evidence](construct/lanes/iproute/runs/host-20261215-iproute/evidence.json)

## kmod 34.4

Loads and inspects kernel modules, which add drivers and other kernel functions.

Load the dummy networking module, find it in the loaded-module list, and check its name and installed file path. Check the kmod version.

The updated module tools work with the reused host-ctr kernel and its modules. The fixture is removed during cleanup.

Both architecture builds passed. Runtime result: **PASS** on `aws-k8s-1.37`, instance `i-0bb699f322cd314f5`.

Selected unchanged lines from [modinfo-name](construct/lanes/kmod/runs/host-20261215-kmod/artifacts/C007.stdout), [version](construct/lanes/kmod/runs/host-20261215-kmod/artifacts/C009.stdout), [run result](construct/execution/host-20261215-kmod/run.stdout):

```text
dummy
kmod version 34.4
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/kmod/runs/host-20261215-kmod/testing-done.md) · [Native evidence](construct/lanes/kmod/runs/host-20261215-kmod/evidence.json)

## makedumpfile 1.8.0

Saves a compact memory dump after a kernel crash so a failure can be investigated.

Boot a disposable aws-dev machine with reserved crash memory and unencrypted test storage. Confirm the crash-capture kernel is loaded, deliberately crash only that machine, and wait for it to reboot. Verify a dump larger than 1 MB, its KDUMP header, saved crash messages and re-armed crash capture.

The new executable participates in an actual crash-and-recovery cycle. This test uses a custom image because the crash kernel cannot unlock the normal encrypted data partition; it does not prove crash capture on encrypted variants.

Both architecture builds passed. Runtime result: **PASS** on `aws-dev`, instance `i-0ba23a8ba4b574787`.

Selected unchanged lines from [makedumpfile-version](construct/lanes/kdump/runs/host-20261215-kdump/artifacts/C012.stdout), [vmcore-size](construct/lanes/kdump/runs/host-20261215-kdump/artifacts/C026.stdout), [vmcore-header](construct/lanes/kdump/runs/host-20261215-kdump/artifacts/C027.stdout), [run result](construct/execution/host-20261215-kdump/run.stdout):

```text
makedumpfile: version 1.8.0 (released on 27 Oct 2026)
98871274
KDUMP   
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/kdump/runs/host-20261215-kdump/testing-done.md) · [Native evidence](construct/lanes/kdump/runs/host-20261215-kdump/evidence.json)

## nvme-cli 3.3

Inspects NVMe storage devices, including EC2 EBS disks.

List the attached EBS devices, send controller-identification and namespace-identification commands to the real device, and read its model and capacity fields. Check Bottlerocket's ghostdog helper can still read the EBS device name using the legacy binary-output command. Verify the CLI and its newly integrated library match the built package.

The major-version update can discover and query the boot storage through its integrated libnvme3. The commands are read-only; formatting, firmware updates and NVMe-over-Fabrics are outside this test.

Both architecture builds passed. Runtime result: **PASS** on `aws-k8s-1.37`, instance `i-027b5ab5b982f2b47`.

Selected unchanged lines from [version](construct/lanes/nvme-cli-v3/runs/host-20261215-nvme-cli-v3/artifacts/C007.stdout), [id-ns](construct/lanes/nvme-cli-v3/runs/host-20261215-nvme-cli-v3/artifacts/C006.stdout), [ghostdog-device-name](construct/lanes/nvme-cli-v3/runs/host-20261215-nvme-cli-v3/artifacts/C010.stdout), [run result](construct/execution/host-20261215-nvme-cli-v3/run.stdout):

```text
nvme version 3.3 (git 3.3)
libnvme version 3.3 (git 3.3)
nsze     : 0x400000
XVD_DEVICE_NAME=xvda
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/nvme-cli-v3/runs/host-20261215-nvme-cli-v3/testing-done.md) · [Native evidence](construct/lanes/nvme-cli-v3/runs/host-20261215-nvme-cli-v3/evidence.json)

## strace 7.3

Records the system calls that a program makes to the kernel.

Trace a successful program launch and verify the recorded execve call. Trace an intentionally failing ls command and check that strace preserves its exit code of 2.

Tracing and child-process exit-code handling both work. The intentional failure is a passing negative test.

Both architecture builds passed. Runtime result: **PASS** on `aws-dev`, instance `i-066f06257e9b57c71`.

Selected unchanged lines from [version](construct/lanes/strace/runs/host-20261215-strace/artifacts/C005.stdout), [trace-file](construct/lanes/strace/runs/host-20261215-strace/artifacts/C007.stdout), [run result](construct/execution/host-20261215-strace/run.stdout):

```text
strace -- version 7.3
2695  execve("/usr/bin/true", ["true"], 0x7fff1dba5e98 /* 6 vars */) = 0
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/strace/runs/host-20261215-strace/testing-done.md) · [Native evidence](construct/lanes/strace/runs/host-20261215-strace/evidence.json)

## xfsprogs 7.3.0

Creates, inspects and checks XFS filesystems, the format Bottlerocket uses for local data.

Create a filesystem on an owned 512 MiB virtual disk backed by a temporary file. Read its label and block count, mount it, write and flush 1 MiB, read back the file size and filesystem geometry, unmount it and run a read-only repair check. A separate integration test builds striped storage from two local NVMe disks and checks that container and Kubernetes data directories use it.

Formatting, mounted I/O, metadata inspection and consistency checking work. The extra storage test checks Bottlerocket bootstrap integration; these are functional tests, not a storage benchmark.

Both architecture builds passed. Runtime result: **PASS** on `aws-k8s-1.37`, instance `i-073e6e0199bd4070c`.

Selected unchanged lines from [version](construct/lanes/xfsprogs/runs/host-20261215-xfsprogs/artifacts/C009.stdout), [io-write](construct/lanes/xfsprogs/runs/host-20261215-xfsprogs/artifacts/C012.stdout), [repair-check](construct/lanes/xfsprogs/runs/host-20261215-xfsprogs/artifacts/C016.stdout), [run result](construct/execution/host-20261215-xfsprogs/run.stdout):

```text
mkfs.xfs version 7.3.0
wrote 1048576/1048576 bytes at offset 0
No modify flag set, skipping filesystem flush and exiting.
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/xfsprogs/runs/host-20261215-xfsprogs/testing-done.md) · [Native evidence](construct/lanes/xfsprogs/runs/host-20261215-xfsprogs/evidence.json)

## libtss2 4.2.3

Provides the libraries used to communicate with a TPM, the machine security device.

Use tpm2_getcap on a NitroTPM-enabled aws-mantle-1 instance to read fixed TPM properties. Capture dynamic-loader bindings to verify that the host ESYS, SYS, MU, RC, TCTI loader and device libraries are used.

The updated libraries load together and complete a TPM query on the EC2 instance. Key sealing and every TPM command are outside this test.

Both architecture builds passed. Runtime result: **PASS** on `aws-mantle-1`, instance `i-0cc333ac595e9eec6`.

Selected unchanged lines from [getcap](construct/lanes/libtss2/runs/host-20261215-libtss2/artifacts/C005.stdout), [run result](construct/execution/host-20261215-libtss2/run.stdout):

```text
TPM2_PT_MANUFACTURER:
  raw: 0x414D5A4E
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/libtss2/runs/host-20261215-libtss2/testing-done.md) · [Native evidence](construct/lanes/libtss2/runs/host-20261215-libtss2/evidence.json)

## readline 8.3.6

Provides interactive command-line input for programs such as the nft firewall tool.

Feed create and delete commands through nft interactive mode. Check that the temporary table appears and disappears, and use loader output to confirm nft used the host Readline library.

Interactive command processing works with Readline 8.3 plus upstream patches 001 through 006. Those patches were already present; RPM inventory correctly continues to say 8.3. Fresh upstream hashes and the patched source patchlevel of 6 prove the requested patch level.

Both architecture builds passed. Runtime result: **PASS** on `aws-k8s-1.37`, instance `i-0481e8bac59593e73`.

Selected unchanged lines from [interactive-add](construct/lanes/readline/runs/host-20261215-readline/artifacts/C006.stdout), [interactive-delete](construct/lanes/readline/runs/host-20261215-readline/artifacts/C009.stdout), [run result](construct/execution/host-20261215-readline/run.stdout):

```text
nft> add table inet brtest_2c3c6fed
nft> delete table inet brtest_2c3c6fed
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/readline/runs/host-20261215-readline/testing-done.md) · [Native evidence](construct/lanes/readline/runs/host-20261215-readline/evidence.json)

## libffi 3.8.3

Helps a program call functions supplied by another software library.

Start vmware-toolbox-cmd and ask the operating system to resolve all library functions immediately. Record which library supplies those functions. Check that its GObject dependency finds the required ffi functions in the new host libffi. The program is expected to refuse normal operation on EC2 because it is not a VMware virtual machine.

The library loads and supplies the functions needed by a real dependent program. This is a compatibility check; it does not exercise every supported function-call type or prove VMware operation.

Both architecture builds passed. Runtime result: **PASS** on `aws-dev`, instance `i-0927573a9f7e9a9c0`.

Selected unchanged lines from [bind](construct/lanes/libffi/runs/host-20261215-libffi/artifacts/C005.stdout), [run result](construct/execution/host-20261215-libffi/run.stdout):

```text
vmware-toolbox-cmd must be run inside a virtual machine.
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/libffi/runs/host-20261215-libffi/testing-done.md) · [Native evidence](construct/lanes/libffi/runs/host-20261215-libffi/evidence.json)

## libinih 63

Reads INI text configuration files for programs such as the XFS filesystem formatter.

Give mkfs.xfs a valid INI file that disables the reflink file-copy feature and check both successful parsing and the resulting setting. Capture loader bindings to the new libinih. Then give it an unknown option and require a clear line-2 parsing error.

A real consumer accepts valid configuration, applies it and rejects invalid configuration. All disk operations use a disposable loop device.

Both architecture builds passed. Runtime result: **PASS** on `aws-k8s-1.37`, instance `i-0aca1220c34024cb0`.

Selected unchanged lines from [mkfs-good-config](construct/lanes/libinih/runs/host-20261215-libinih/artifacts/C010.stdout), [mkfs-bad-config](construct/lanes/libinih/runs/host-20261215-libinih/artifacts/C013.stdout), [run result](construct/execution/host-20261215-libinih/run.stdout):

```text
Parameters parsed from config file /local/brtest/host-20261215-libinih/work/good.conf successfully
/local/brtest/host-20261215-libinih/work/bad.conf: Unrecognised input on line 2. Aborting.
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/libinih/runs/host-20261215-libinih/testing-done.md) · [Native evidence](construct/lanes/libinih/runs/host-20261215-libinih/evidence.json)

## rdma-core 66.0

Provides libraries and tools for adapters that can transfer data directly between computers' memory. The test uses an AWS Elastic Fabric Adapter, or EFA.

Launch an EFA-capable instance, enumerate the device through libibverbs, query its Amazon vendor ID and active port, and check the RDMA link state through the kernel interface.

Device discovery and active-port queries work through the EFA provider. Construct declares the result PARTIAL because Bottlerocket does not ship an RDMA traffic generator; no data transfer between RDMA peers is claimed.

Both architecture builds passed. Runtime result: **PARTIAL** on `aws-k8s-1.37`, instance `i-074f80d285bc5e4e4`.

Selected unchanged lines from [devinfo](construct/lanes/rdma-core/runs/host-20261215-rdma-core/artifacts/C005.stdout), [run result](construct/execution/host-20261215-rdma-core/run.stdout):

```text
	vendor_id:			0x1d0f
			state:			PORT_ACTIVE (4)
verdict: Partial
exit: 3
```

[All checks and expected exit codes](construct/lanes/rdma-core/runs/host-20261215-rdma-core/testing-done.md) · [Native evidence](construct/lanes/rdma-core/runs/host-20261215-rdma-core/evidence.json)

## ecs-agent 1.108.3

Registers the machine with Amazon ECS and starts and manages its container tasks.

Boot the updated ECS image, verify its exact EC2 instance registers, and run a bridge-network task that exits successfully. Execute a command inside a running task with ECS Exec. Run an awsvpc task, check its attached network interface and successful metadata access, and verify Docker and docker-init behavior.

Registration, task execution, remote command execution and both tested network modes work. Account-wide ENI trunking and the internal MACIS suite are not covered.

Both architecture builds passed. Runtime result: **PASS** on `aws-ecs-4`, instance `i-010c1e6c279c3ed1a`.

Selected unchanged lines from [ecs-exec](construct/lanes/ecs/runs/host-20261215-ecs/artifacts/C010.stdout), [run result](construct/execution/host-20261215-ecs/run.stdout):

```text
brtest-exec-907173f9
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/ecs/runs/host-20261215-ecs/testing-done.md) · [Native evidence](construct/lanes/ecs/runs/host-20261215-ecs/evidence.json)

## aws-otel-collector 0.51.0

Receives and forwards application telemetry such as traces and metrics.

Start the already-current 0.51.0 collector with a local input for trace data and a debug output. Require its ready message and keep it running until a 10-second timeout. Give it an invalid output plugin and require startup to fail. Match the executable bytes to the 0.51.0 RPM.

The collector starts with a valid pipeline and rejects an invalid one. This does not test telemetry delivery to an AWS backend. Its existing build reports latest at startup rather than 0.51.0; RPM identity and byte checks establish the tested version.

Both architecture builds passed. Runtime result: **PASS** on `aws-dev`, instance `i-035137104edd12080`.

Selected unchanged lines from [run](construct/lanes/aws-otel-collector/runs/host-20261215-aws-otel-collector/artifacts/C009.stdout), [rejects](construct/lanes/aws-otel-collector/runs/host-20261215-aws-otel-collector/artifacts/C008.stdout), [run result](construct/execution/host-20261215-aws-otel-collector/run.stdout):

```text
2026-12-15T02:39:58.157Z	info	service@v0.158.0/service.go:282	Everything is ready. Begin running and processing data.	{"resource": {"service.instance.id": "ebd0fb58-50c9-4e2e-a34c-a8aefd8afcb9", "service.name": "aws-otel-collector", "service.version": "latest"}}
'exporters' unknown type: "brtestnone" for id: "brtestnone" (valid values: [otlp datadog logzio loadbalancing prometheus_remote_write kafka otlp_http otlphttp awscloudwatchlogs signalfx file load_balancing awsemf debug otlp_grpc awsxray prometheusremotewrite prometheus])
verdict: Pass
exit: 0
```

[All checks and expected exit codes](construct/lanes/aws-otel-collector/runs/host-20261215-aws-otel-collector/testing-done.md) · [Native evidence](construct/lanes/aws-otel-collector/runs/host-20261215-aws-otel-collector/evidence.json)


## Cleanup and evidence integrity

The saved results passed Construct's evidence-format checks. Recomputing
the pass/fail decisions from saved output produced the same results, and
every referenced output file matched its recorded fingerprint.
Construct's commands to find leftover resources, clean them up and check
again succeeded for every attempt.

The independent [cloud cleanup audit](evidence/cleanup/cloud-complete.json)
verified terminated test instances, no remaining run-tagged network or storage
resources, preservation of the warm EKS and ECS clusters, and unchanged baseline
EKS access. The four test AMIs and their snapshots were deleted after testing.
The [local cleanup receipt](evidence/cleanup/complete.json) confirms restoration
of temporary configurations and the ARM checkout's original source bytes,
and removal of the run-owned registry.

This directory contains byte-for-byte copies of selected original receipts.
The [export manifest](export-manifest.json) records their hashes.
All 764 referenced native artifacts were verified before publication.
Credentials, kubeconfigs, binaries, RPMs and disk images are excluded.
The AMI IDs above are historical test identities, not retained launch targets.
Absolute paths in receipts record the execution context.

The repository-root checksum file covers previous and new evidence:

```sh
sha256sum -c SHA256SUMS
```
