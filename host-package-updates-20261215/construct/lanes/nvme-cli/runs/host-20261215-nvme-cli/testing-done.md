### Result

**FAIL** for `brtest run nvme-cli` (run `host-20261215-nvme-cli`, judge 6) on aws-k8s-1.37 x86_64 m5.large (ami-0393748551873fc42, i-0824e0f48c8f5f1bd, Bottlerocket OS 1.71.0 (aws-k8s-1.37), kernel 6.18.62).

- `id-ctrl: stdout is not JSON`

### Not proven

Nothing: every declared check, the clean-host rule and every expected version were evaluated.

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | list | host-sheltie | `nvme list -o json` | 0 | PASS |
| C005 | id-ctrl | host-sheltie | `nvme id-ctrl /dev/nvme0 -o json` | 0 | FAIL (stdout is not JSON) |
| C006 | id-ns | host-sheltie | `nvme id-ns /dev/nvme0n1` | 0 | PASS |
| C007 | version | host-sheltie | `nvme --version` | 0 | PASS |
| C008 | nvme-cli-artifact-0 | host-sheltie | `sha256sum /usr/lib/libnvme3.so.1.0.0` | 0 | PASS |
| C009 | nvme-cli-artifact-1 | host-sheltie | `sha256sum /usr/sbin/nvme` | 0 | PASS |
| C010 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C011 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C012 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C013 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C014 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C015 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-0824e0f48c8f5f1bd` | 0 | INFO |

C005 `id-ctrl` (FAIL):

stdout, 2616 bytes, sha256 `e9c102f1bd0bf64262be78ecf489d5c51e8a7d2a4364647df0833fbff7a8c3a7`:

```
WARNING: 'id-ctrl' is deprecated and will be removed in the next major version, use 'nvme id ctrl' instead
{
  "product_name":"Non-Volatile memory controller: Amazon.com, Inc. NVMe EBS Controller",
  "vid":7439,
  "ssvid":7439,
  "sn":"vol0a607170a4c5e3c4d",
  "mn":"Amazon Elastic Block Store",
  "fr":"1.0",
  "rab":32,
  "ieee":10486492,
  "cmic":0,
  "mdts":6,
  "cntlid":0,
  "ver":65536,
  "rtd3r":0,
  "rtd3e":0,
  "oaes":256,
  "ctratt":0,
  "rrls":0,
  "bpcap":0,
[... 115 lines omitted ...]
      "read_lat":0,
      "write_tput":0,
      "write_lat":0,
      "idle_power":0,
      "idle_scale":0,
      "active_power":0,
      "active_power_work":0,
      "active_scale":0,
      "emerg_power_fail_recover_time":0,
      "emerg_power_fail_recover_scale":0,
      "force_quiesce_vault_time":0,
      "force_quiesce_vault_scale":0,
      "emerg_power_fail_vault_time":0,
      "emerg_power_fail_vault_scale":0,
      "max_bandwidth":0,
      "max_bandwidth_scale":0,
      "min_idle_io_exit_lat_limit":0
    }
  ]
}
```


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
| nvme-cli | 3.3 | 3.3 (C011) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

