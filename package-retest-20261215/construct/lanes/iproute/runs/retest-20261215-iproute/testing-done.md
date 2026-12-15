### Result

**PASS** for `brtest run iproute` (run `retest-20261215-iproute`, judge 6) on aws-k8s-1.37 x86_64 m5.large (ami-01b82234c9b4b21e3, i-08d51562d7d08a7ba, Bottlerocket OS 1.71.0 (aws-k8s-1.37), kernel 6.18.62).

- `version: iproute expected 7.3.0 observed 7.3.0`

### Not proven

Nothing: every declared check, the clean-host rule and every expected version were evaluated.

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | fixture-net-setup | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } run=$(h ls -a /run) \|\| exit 1 if has_line "$run" netns; then   mounts=$(h findmnt -n -r -o TARGET) \|\| exit 1   if has_line "$mounts" /run/netns; then     echo netns=mount   else     echo netns=dir   fi else   echo netns=absent fi h nft list tables  sh` | 0 | PASS |
| C005 | fixture-mod-setup | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" mods=$(h ls /sys/module) \|\| exit 1 if has_line "$mods" "$(printf '%s' "$1" \| tr - _)"; then   echo present else   echo absent fi  sh dummy` | 0 | PASS |
| C006 | link-add | host-sheltie | `ip link add brtdf986c type dummy` | 0 | PASS |
| C007 | addr-add | host-sheltie | `ip addr add 198.51.100.9/32 dev brtdf986c` | 0 | PASS |
| C008 | link-up | host-sheltie | `ip link set brtdf986c up` | 0 | PASS |
| C009 | addr-json | host-sheltie | `ip -j addr show dev brtdf986c` | 0 | PASS |
| C010 | qdisc | host-sheltie | `tc qdisc show dev brtdf986c` | 0 | PASS |
| C011 | netns-add | host-sheltie | `ip netns add brtest-df986cf4` | 0 | PASS |
| C012 | netns-link | host-sheltie | `ip -n brtest-df986cf4 -j link show` | 0 | PASS |
| C013 | sockets | host-sheltie | `ss -u -l -n` | 0 | PASS |
| C014 | netns-del | host-sheltie | `ip netns del brtest-df986cf4` | 0 | PASS |
| C015 | link-del | host-sheltie | `ip link del brtdf986c` | 0 | PASS |
| C016 | link-gone | host-sheltie | `ip link show brtdf986c` | 1 | PASS |
| C017 | version | host-sheltie | `ip -V` | 0 | PASS |
| C018 | iproute-artifact-0 | host-sheltie | `sha256sum /usr/sbin/ip` | 0 | PASS |
| C019 | iproute-artifact-1 | host-sheltie | `sha256sum /usr/sbin/rdma` | 0 | PASS |
| C020 | iproute-artifact-2 | host-sheltie | `sha256sum /usr/sbin/ss` | 0 | PASS |
| C021 | iproute-artifact-3 | host-sheltie | `sha256sum /usr/sbin/tc` | 0 | PASS |
| C022 | fixture-mod-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" m=$(printf '%s' "$1" \| tr - _) mods=$(h ls /sys/module) \|\| exit 1 if has_line "$mods" "$m"; then   h rmmod "$m" fi  sh dummy` | 0 | PASS, 2 attempts from C022 |
| C024 | fixture-net-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" tables=$(h nft list tables) \|\| exit 1 rc=0 for t in iptables:ip ip6tables:ip6; do   has_line "$tables" "table ${t#*:} filter" \|\| continue   rules=$(h "${t%%:*}" -S) \|\| { rc=1; continue; }   if has_line "$rules" "-N $1"; then     h "${t%%:*}" -F "$1" \|\| rc=1     h "${t%%:*}" -X "$1" \|\| rc=1   fi done exit $rc  sh BRTEST-df986cf4` | 0 | PASS, 8 attempts from C024 |
| C032 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C033 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C034 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C035 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C036 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C037 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-08d51562d7d08a7ba` | 0 | INFO |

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
| iproute | 7.3.0 | 7.3.0 (C033) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

