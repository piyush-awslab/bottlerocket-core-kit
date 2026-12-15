### Result

**PARTIAL** for `brtest run rdma-core` (run `retest-20261215-rdma-core`, judge 6) on aws-k8s-1.37 x86_64 c5n.9xlarge (ami-01b82234c9b4b21e3, i-08db8081dcdf684e1, Bottlerocket OS 1.71.0 (aws-k8s-1.37), kernel 6.18.62).

- `rdma-traffic: not provable: no shipped program moves RDMA data: rdma-core.spec %exclude's the pingpong, rping and rdma_client/server tools`

### Not proven

- `rdma-traffic: not provable: no shipped program moves RDMA data: rdma-core.spec %exclude's the pingpong, rping and rdma_client/server tools`

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | devices | host-sheltie | `ibv_devices` | 0 | PASS |
| C005 | devinfo | host-sheltie | `ibv_devinfo -v` | 0 | PASS |
| C006 | rdma-link | host-sheltie | `rdma link show` | 0 | PASS |
| C007 | rdma-core-artifact-0 | host-sheltie | `sha256sum /usr/bin/ibv_devices` | 0 | PASS |
| C008 | rdma-core-artifact-1 | host-sheltie | `sha256sum /usr/bin/ibv_devinfo` | 0 | PASS |
| C009 | rdma-core-artifact-2 | host-sheltie | `sha256sum /usr/lib/libibverbs.so.1.19.66.0` | 0 | PASS |
| C010 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C011 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C012 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C013 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C014 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C015 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-08db8081dcdf684e1` | 0 | INFO |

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
| rdma-core | 66.0 | 66.0 (C011) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

