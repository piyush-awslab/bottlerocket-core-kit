### Result

**PASS** for `brtest run ephemeral-storage` (run `retest-20261215-ephemeral-storage`, judge 6) on aws-k8s-1.37 x86_64 i7ie.2xlarge (ami-01b82234c9b4b21e3, i-00b863caee405ad0f, Bottlerocket OS 1.71.0 (aws-k8s-1.37), kernel 6.18.62).

- `version: xfsprogs expected 7.3.0 observed 7.3.0`

### Not proven

- `version of mdadm (4.6): observed, not asserted`

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | mdadm-raid0 | host-sheltie | `mdadm --detail --export /dev/md/ephemeral` | 0 | PASS |
| C005 | xfs-filesystem | host-sheltie | `findmnt -no FSTYPE /mnt/.ephemeral` | 0 | PASS |
| C006 | xfs-stripe | host-sheltie | `xfs_spaceman -c info /mnt/.ephemeral` | 0 | PASS |
| C007 | containerd-bound | host-sheltie | `findmnt -no SOURCE /var/lib/containerd` | 0 | PASS |
| C008 | kubelet-bound | host-sheltie | `findmnt -no SOURCE /var/lib/kubelet` | 0 | PASS |
| C009 | list-dirs | control-container | `apiclient ephemeral-storage list-dirs -f json` | 0 | PASS |
| C010 | xfsprogs-artifact-0 | host-sheltie | `sha256sum /usr/sbin/mkfs.xfs` | 0 | PASS |
| C011 | xfsprogs-artifact-1 | host-sheltie | `sha256sum /usr/sbin/xfs_db` | 0 | PASS |
| C012 | xfsprogs-artifact-2 | host-sheltie | `sha256sum /usr/sbin/xfs_io` | 0 | PASS |
| C013 | xfsprogs-artifact-3 | host-sheltie | `sha256sum /usr/sbin/xfs_repair` | 0 | PASS |
| C014 | xfsprogs-artifact-4 | host-sheltie | `sha256sum /usr/sbin/xfs_spaceman` | 0 | PASS |
| C015 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C016 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C017 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C018 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C019 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C020 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-00b863caee405ad0f` | 0 | INFO |

### Clean host

Clean-host verdict: PASS.

- Failed units: none.
- Journal, priority err and above: 2 lines, 2 explained by the allowlist, 0 unexplained.
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
- dmesg, levels 0 to 3 and AVC denials: 2 lines, 2 explained by the allowlist, 0 unexplained.
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
- Allowlist entries that matched nothing: kubelet-unjoined, piix4-smbus-bios-probe, ipmi-si-no-bmc, spcr-access-width, amd-vi-acpihid-uid, aws-dev-crypt-resize, aws-dev-agetty-tty1-eio, aws-ecs-3-crypt-resize, efivarfs-blacklisted, retbleed-retpoline-warning, nvidia-nvlink-empty-line.

### Versions

| Package | Expected | Observed | Result |
| :- | :- | :- | :- |
| mdadm | none | 4.6 (C016) | observed, not asserted |
| xfsprogs | 7.3.0 | 7.3.0 (C016) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

