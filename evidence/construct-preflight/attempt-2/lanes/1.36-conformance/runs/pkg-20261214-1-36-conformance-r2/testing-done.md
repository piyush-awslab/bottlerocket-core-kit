### Result

**PASS** for `brtest run kubernetes/conformance` (run `pkg-20261214-1-36-conformance-r2`, judge 6) on aws-k8s-1.36 x86_64 m5.xlarge (ami-0dfe40343a72ed6e3, i-00484b4f310509173, Bottlerocket OS 1.71.0 (aws-k8s-1.36), kernel 6.18.62).

- `version: aws-iam-authenticator expected 0.7.25 observed 0.7.25`
- `version: aws-signing-helper expected 1.8.7 observed 1.8.7`
- `version: ecr-credential-provider-1.36 expected 1.36.2 observed 1.36.2`
- `version: kubelet-1.36 expected 1.36.5 observed 1.36.5`

### Not proven

Nothing: every declared check, the clean-host rule and every expected version were evaluated.

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C005 | nodes-ready | kubectl-runner | `kubectl-1.36 --request-timeout=60s get nodes -o json` | 0 | PASS, 4 attempts from C005 |
| C009 | cluster-addons | kubectl-runner | `kubectl-1.36 --request-timeout=60s get ds/aws-node ds/kube-proxy deploy/coredns -n kube-system -o json` | 0 | PASS |
| C031 | conformance-suite | kubectl-runner | `kubectl-1.36 --request-timeout=60s logs brtest-c5b9a9bc-e2e -n brtest-c5b9a9bc --tail=400` | 0 | PASS, 22 attempts from C010 |
| C032 | conformance-exit | kubectl-runner | `kubectl-1.36 --request-timeout=60s get pod brtest-c5b9a9bc-e2e -n brtest-c5b9a9bc -o json` | 0 | PASS |
| C033 | published | aws-cli-runner | `brtest: published values` | 0 | INFO |
| C034 | kubelet-binary-sha256 | host-sheltie | `sha256sum /usr/bin/kubelet` | 0 | PASS |
| C035 | ecr-provider-binary-sha256 | host-sheltie | `sha256sum /usr/libexec/kubernetes/kubelet/plugins/ecr-credential-provider` | 0 | PASS |
| C036 | signing-helper-binary-sha256 | host-sheltie | `sha256sum /usr/bin/aws_signing_helper` | 0 | PASS |
| C037 | iam-authenticator-binary-sha256 | host-sheltie | `sha256sum /usr/bin/aws-iam-authenticator` | 0 | PASS |
| C038 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C039 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C040 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C041 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C042 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-00484b4f310509173` | 0 | INFO |

Output of failed checks is in evidence.json and artifacts/.

### Clean host

Clean-host verdict: PASS.

- Failed units: none.
- Journal, priority err and above: 2 lines, 2 explained by the allowlist, 0 unexplained.
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
- dmesg, levels 0 to 3 and AVC denials: 2 lines, 2 explained by the allowlist, 0 unexplained.
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
- Allowlist entries that matched nothing: kubelet-unjoined, piix4-smbus-bios-probe, ipmi-si-no-bmc, spcr-access-width, amd-vi-acpihid-uid, aws-dev-crypt-resize, aws-dev-agetty-tty1-eio, aws-ecs-3-crypt-resize, efivarfs-blacklisted, retbleed-retpoline-warning, nvidia-nvlink-empty-line.

### Versions

| Package | Expected | Observed | Result |
| :- | :- | :- | :- |
| aws-iam-authenticator | 0.7.25 | 0.7.25 (C004) | PASS |
| aws-signing-helper | 1.8.7 | 1.8.7 (C004) | PASS |
| ecr-credential-provider-1.36 | 1.36.2 | 1.36.2 (C004) | PASS |
| kubelet-1.36 | 1.36.5 | 1.36.5 (C004) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

