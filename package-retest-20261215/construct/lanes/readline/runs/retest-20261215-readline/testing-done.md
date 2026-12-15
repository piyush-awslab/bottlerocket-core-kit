### Result

**PASS** for `brtest run readline` (run `retest-20261215-readline`, judge 6) on aws-k8s-1.37 x86_64 m5.large (ami-01b82234c9b4b21e3, i-01e66d122b52d249e, Bottlerocket OS 1.71.0 (aws-k8s-1.37), kernel 6.18.62).

- `version: readline expected 8.3 observed 8.3`

### Not proven

Nothing: every declared check, the clean-host rule and every expected version were evaluated.

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | fixture-work-setup | host-sheltie | `mkdir -p -- /local/brtest/retest-20261215-readline/work /local/brtest/retest-20261215-readline/work/ld-nft` | 0 | PASS |
| C005 | fixture-net-setup | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } run=$(h ls -a /run) \|\| exit 1 if has_line "$run" netns; then   mounts=$(h findmnt -n -r -o TARGET) \|\| exit 1   if has_line "$mounts" /run/netns; then     echo netns=mount   else     echo netns=dir   fi else   echo netns=absent fi h nft list tables  sh` | 0 | PASS |
| C006 | interactive-add | host-sheltie | `env LD_BIND_NOW=1 LD_DEBUG=bindings LD_DEBUG_OUTPUT=/local/brtest/retest-20261215-readline/work/ld-nft/b TERM=dumb /usr/sbin/nft -i` | 0 | PASS |
| C007 | nft-binds-libreadline | host-sheltie | `grep -r -l -E to (/(x86_64\|aarch64)-bottlerocket-linux-gnu/sys-root)?/usr/lib/libreadline\.so\.8 \[0\]: normal symbol /local/brtest/retest-20261215-readline/work/ld-nft` | 0 | PASS |
| C008 | table-exists | host-sheltie | `/usr/sbin/nft list table inet brtest_81c3d581` | 0 | PASS |
| C009 | interactive-delete | host-sheltie | `env TERM=dumb /usr/sbin/nft -i` | 0 | PASS |
| C010 | table-gone | host-sheltie | `/usr/sbin/nft list table inet brtest_81c3d581` | 1 | PASS |
| C011 | readline-artifact-0 | host-sheltie | `sha256sum /usr/lib/libreadline.so.8.3` | 0 | PASS |
| C012 | fixture-net-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" tables=$(h nft list tables) \|\| exit 1 rc=0 for t in iptables:ip ip6tables:ip6; do   has_line "$tables" "table ${t#*:} filter" \|\| continue   rules=$(h "${t%%:*}" -S) \|\| { rc=1; continue; }   if has_line "$rules" "-N $1"; then     h "${t%%:*}" -F "$1" \|\| rc=1     h "${t%%:*}" -X "$1" \|\| rc=1   fi done exit $rc  sh BRTEST-81c3d581` | 0 | PASS, 8 attempts from C012 |
| C020 | fixture-work-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" "${2:?}" h rm -rf --one-file-system -- "$1" \|\| exit 1 if exists "$2"; then   h rmdir --ignore-fail-on-non-empty -- "$2" \|\| exit 1 fi  sh /local/brtest/retest-20261215-readline/work /local/brtest/retest-20261215-readline` | 0 | PASS, 2 attempts from C020 |
| C022 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C023 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C024 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C025 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C026 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C027 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-01e66d122b52d249e` | 0 | INFO |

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
| readline | 8.3 | 8.3 (C023) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

