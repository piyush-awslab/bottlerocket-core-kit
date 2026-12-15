### Result

**PASS** for `brtest run nvme-cli` (run `host-20261215-nvme-cli-v3`, judge 6) on aws-k8s-1.37 x86_64 m5.large (ami-0393748551873fc42, i-027b5ab5b982f2b47, Bottlerocket OS 1.71.0 (aws-k8s-1.37), kernel 6.18.62).

- `version: nvme-cli expected 3.3 observed 3.3`

### Not proven

Nothing: every declared check, the clean-host rule and every expected version were evaluated.

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | list | host-sheltie | `nvme list -o json` | 0 | PASS |
| C005 | id-ctrl | host-sheltie | `nvme id ctrl /dev/nvme0 -o json` | 0 | PASS |
| C006 | id-ns | host-sheltie | `nvme id ns /dev/nvme0n1` | 0 | PASS |
| C007 | version | host-sheltie | `nvme --version` | 0 | PASS |
| C008 | nvme-cli-artifact-0 | host-sheltie | `sha256sum /usr/lib/libnvme3.so.1.0.0` | 0 | PASS |
| C009 | nvme-cli-artifact-1 | host-sheltie | `sha256sum /usr/sbin/nvme` | 0 | PASS |
| C010 | ghostdog-device-name | host-sheltie | `ghostdog ebs-device-name /dev/nvme0n1` | 0 | PASS |
| C011 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C012 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C013 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C014 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C015 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C016 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-027b5ab5b982f2b47` | 0 | INFO |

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
| nvme-cli | 3.3 | 3.3 (C012) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

