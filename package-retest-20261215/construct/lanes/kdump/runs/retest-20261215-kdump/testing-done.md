### Result

**PASS** for `brtest run kdump` (run `retest-20261215-kdump`, judge 6) on aws-dev x86_64 m5.large (ami-01048391cf9bda61f, i-083f9bd4aed58b54e, Bottlerocket OS 1.71.0 (aws-dev), kernel 6.18.62).

- `version: makedumpfile expected 1.8.0 observed 1.8.0`

### Not proven

- `version of kexec-tools (2.0.32): observed, not asserted`
- `version of libelf (0.197): observed, not asserted`

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS, 2 attempts from C001 |
| C020 | os | control-container | `apiclient get os` | 0 | INFO, 2 attempts from C002 |
| C021 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO, 2 attempts from C003 |
| C022 | kernel | host-sheltie | `uname -r` | 0 | INFO, 2 attempts from C004 |
| C005 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS, 2 attempts from C005 |
| C024 | boot-id | host-sheltie | `cat /proc/sys/kernel/random/boot_id` | 0 | INFO, 2 attempts from C006 |
| C025 | ab-state | host-sheltie | `signpost status` | 0 | INFO, 2 attempts from C007 |
| C008 | crashkernel-cmdline | host-sheltie | `grep crashkernel= /proc/cmdline` | 0 | PASS |
| C009 | kexec-crash-loaded | host-sheltie | `cat /sys/kernel/kexec_crash_loaded` | 0 | PASS |
| C010 | load-crash-kernel-success | host-sheltie | `systemctl show -p Result --value load-crash-kernel.service` | 0 | PASS |
| C011 | kexec-version | host-sheltie | `kexec --version` | 0 | PASS |
| C012 | makedumpfile-version | host-sheltie | `makedumpfile -v` | 0 | PASS |
| C013 | makedumpfile-artifact-0 | host-sheltie | `sha256sum /usr/sbin/makedumpfile` | 0 | PASS |
| C014 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS, 2 attempts from C014 |
| C015 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS, 2 attempts from C015 |
| C016 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS, 2 attempts from C016 |
| C017 | dumped-crash-trigger | host-sheltie | `tee /proc/sysrq-trigger` | none | ERROR (ExecutionTimedOut: status TimedOut (DeliveryTimedOut): ) |
| C018 | dumped-gate | host-sheltie | `cat /proc/sys/kernel/random/boot_id` | 0 | INFO |
| C026 | vmcore-size | host-sheltie | `stat -c %s /var/log/kdump/vmcore.dump` | 0 | PASS |
| C027 | vmcore-header | host-sheltie | `head -c 8 /var/log/kdump/vmcore.dump` | 0 | PASS |
| C028 | dmesg-sysrq | host-sheltie | `grep sysrq: Trigger a crash /var/log/kdump/dmesg.log` | 0 | PASS |
| C029 | dmesg-panic | host-sheltie | `grep Kernel panic /var/log/kdump/dmesg.log` | 0 | PASS |
| C030 | kexec-crash-loaded-again | host-sheltie | `cat /sys/kernel/kexec_crash_loaded` | 0 | PASS |
| C034 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-083f9bd4aed58b54e` | 0 | INFO |

C017 `dumped-crash-trigger` (ERROR):


### Clean host

Clean-host verdict: PASS.

- Failed units: none.
- Journal, priority err and above: 5 lines, 5 explained by the allowlist, 0 unexplained.
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
- dmesg, levels 0 to 3 and AVC denials: 5 lines, 5 explained by the allowlist, 0 unexplained.
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
- Allowlist entries that matched nothing: kubelet-unjoined, piix4-smbus-bios-probe, ipmi-si-no-bmc, spcr-access-width, amd-vi-acpihid-uid, aws-dev-crypt-resize, aws-dev-agetty-tty1-eio, aws-ecs-3-crypt-resize, efivarfs-blacklisted, retbleed-retpoline-warning, nvidia-nvlink-empty-line.

### Versions

| Package | Expected | Observed | Result |
| :- | :- | :- | :- |
| kexec-tools | none | 2.0.32 (C005) | observed, not asserted |
| libelf | none | 0.197 (C005) | observed, not asserted |
| makedumpfile | 1.8.0 | 1.8.0 (C005) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

