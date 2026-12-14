### Result

**PASS** for `brtest run kubernetes/conformance` (run `pkg-20261214-1-33-conformance-r2`, judge 6) on aws-k8s-1.33 x86_64 m5.xlarge (ami-0e20ae3a40a17db44, i-0a36ecda907af8e0f, Bottlerocket OS 1.71.0 (aws-k8s-1.33), kernel 6.12.115).

- `version: aws-iam-authenticator expected 0.7.25 observed 0.7.25`
- `version: aws-signing-helper expected 1.8.7 observed 1.8.7`
- `version: ecr-credential-provider-1.33 expected 1.33.4 observed 1.33.4`
- `version: kubelet-1.33 expected 1.33.13 observed 1.33.13`

### Not proven

Nothing: every declared check, the clean-host rule and every expected version were evaluated.

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C005 | nodes-ready | kubectl-runner | `kubectl-1.33 --request-timeout=60s get nodes -o json` | 0 | PASS, 4 attempts from C005 |
| C009 | cluster-addons | kubectl-runner | `kubectl-1.33 --request-timeout=60s get ds/aws-node ds/kube-proxy deploy/coredns -n kube-system -o json` | 0 | PASS |
| C030 | conformance-suite | kubectl-runner | `kubectl-1.33 --request-timeout=60s logs brtest-844280d3-e2e -n brtest-844280d3 --tail=400` | 0 | PASS, 21 attempts from C010 |
| C031 | conformance-exit | kubectl-runner | `kubectl-1.33 --request-timeout=60s get pod brtest-844280d3-e2e -n brtest-844280d3 -o json` | 0 | PASS |
| C032 | published | aws-cli-runner | `brtest: published values` | 0 | INFO |
| C033 | kubelet-binary-sha256 | host-sheltie | `sha256sum /usr/bin/kubelet` | 0 | PASS |
| C034 | ecr-provider-binary-sha256 | host-sheltie | `sha256sum /usr/libexec/kubernetes/kubelet/plugins/ecr-credential-provider` | 0 | PASS |
| C035 | signing-helper-binary-sha256 | host-sheltie | `sha256sum /usr/bin/aws_signing_helper` | 0 | PASS |
| C036 | iam-authenticator-binary-sha256 | host-sheltie | `sha256sum /usr/bin/aws-iam-authenticator` | 0 | PASS |
| C037 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C038 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C039 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C040 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C041 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-0a36ecda907af8e0f` | 0 | INFO |

Output of failed checks is in evidence.json and artifacts/.

### Clean host

Clean-host verdict: PASS.

- Failed units: none.
- Journal, priority err and above: 3 lines, 3 explained by the allowlist, 0 unexplained.
  - Explained by `retbleed-retpoline-warning`: kernels 6.1 and 6.12 log this at err level on an Intel CPU whose Spectre v2 mitigation is retpolines ([docs/noise/retbleed-retpoline-warning.md](docs/noise/retbleed-retpoline-warning.md)).
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
- dmesg, levels 0 to 3 and AVC denials: 3 lines, 3 explained by the allowlist, 0 unexplained.
  - Explained by `retbleed-retpoline-warning`: kernels 6.1 and 6.12 log this at err level on an Intel CPU whose Spectre v2 mitigation is retpolines ([docs/noise/retbleed-retpoline-warning.md](docs/noise/retbleed-retpoline-warning.md)).
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
- Allowlist entries that matched nothing: kubelet-unjoined, piix4-smbus-bios-probe, ipmi-si-no-bmc, spcr-access-width, amd-vi-acpihid-uid, aws-dev-crypt-resize, aws-dev-agetty-tty1-eio, aws-ecs-3-crypt-resize, efivarfs-blacklisted, nvidia-nvlink-empty-line.

### Versions

| Package | Expected | Observed | Result |
| :- | :- | :- | :- |
| aws-iam-authenticator | 0.7.25 | 0.7.25 (C004) | PASS |
| aws-signing-helper | 1.8.7 | 1.8.7 (C004) | PASS |
| ecr-credential-provider-1.33 | 1.33.4 | 1.33.4 (C004) | PASS |
| kubelet-1.33 | 1.33.13 | 1.33.13 (C004) | PASS |

### Control

Not a control run.

### Residue

Clean: no resource that brtest deletes was left. Reported, never deleted by brtest:

- `NodeObject ip-10-1-0-197.us-west-2.compute.internal`

