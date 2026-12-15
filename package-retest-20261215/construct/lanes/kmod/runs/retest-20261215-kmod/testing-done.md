### Result

**PASS** for `brtest run kmod` (run `retest-20261215-kmod`, judge 6) on aws-k8s-1.37 x86_64 m5.large (ami-01b82234c9b4b21e3, i-0e2700299c5b5505d, Bottlerocket OS 1.71.0 (aws-k8s-1.37), kernel 6.18.62).

- `version: kmod expected 34.4 observed 34.4`

### Not proven

Nothing: every declared check, the clean-host rule and every expected version were evaluated.

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | fixture-mod-setup | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" mods=$(h ls /sys/module) \|\| exit 1 if has_line "$mods" "$(printf '%s' "$1" \| tr - _)"; then   echo present else   echo absent fi  sh dummy` | 0 | PASS |
| C005 | modprobe | host-sheltie | `modprobe dummy` | 0 | PASS |
| C006 | lsmod | host-sheltie | `lsmod` | 0 | PASS |
| C007 | modinfo-name | host-sheltie | `modinfo -F name dummy` | 0 | PASS |
| C008 | modinfo-file | host-sheltie | `modinfo -F filename dummy` | 0 | PASS |
| C009 | version | host-sheltie | `kmod --version` | 0 | PASS |
| C010 | kmod-artifact-0 | host-sheltie | `sha256sum /usr/bin/kmod` | 0 | PASS |
| C011 | fixture-mod-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" m=$(printf '%s' "$1" \| tr - _) mods=$(h ls /sys/module) \|\| exit 1 if has_line "$mods" "$m"; then   h rmmod "$m" fi  sh dummy` | 0 | PASS, 2 attempts from C011 |
| C013 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C014 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C015 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C016 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C017 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C018 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-0e2700299c5b5505d` | 0 | INFO |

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
| kmod | 34.4 | 34.4 (C014) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

