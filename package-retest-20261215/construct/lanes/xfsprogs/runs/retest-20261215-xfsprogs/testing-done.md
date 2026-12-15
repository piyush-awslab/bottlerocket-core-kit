### Result

**PASS** for `brtest run xfsprogs` (run `retest-20261215-xfsprogs`, judge 6) on aws-k8s-1.37 x86_64 m5.large (ami-01b82234c9b4b21e3, i-0dc558e03f2375b4b, Bottlerocket OS 1.71.0 (aws-k8s-1.37), kernel 6.18.62).

- `version: xfsprogs expected 7.3.0 observed 7.3.0`

### Not proven

Nothing: every declared check, the clean-host rule and every expected version were evaluated.

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | fixture-work-setup | host-sheltie | `mkdir -p -- /local/brtest/retest-20261215-xfsprogs/work /local/brtest/retest-20261215-xfsprogs/work/mnt` | 0 | PASS |
| C005 | fixture-disk-setup | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" h mkdir -p -- "$1" \|\| exit 1 state=$(h systemctl show -p ActiveState --value mdmonitor.service) \|\| exit 1 printf 'mdmonitor=%s\n' "$state"  sh /local/brtest/retest-20261215-xfsprogs/disk` | 0 | PASS, 3 attempts from C005 |
| C008 | mkfs | host-sheltie | `mkfs.xfs -f -L brtest /dev/loop0` | 0 | PASS |
| C009 | version | host-sheltie | `mkfs.xfs -V` | 0 | PASS |
| C010 | db-superblock | host-sheltie | `xfs_db -r -c sb 0 -c p dblocks -c p fname /dev/loop0` | 0 | PASS |
| C011 | mount | host-sheltie | `mount -t xfs /dev/loop0 /local/brtest/retest-20261215-xfsprogs/work/mnt` | 0 | PASS |
| C012 | io-write | host-sheltie | `xfs_io -f -c pwrite -S 0x62 0 1m -c fsync /local/brtest/retest-20261215-xfsprogs/work/mnt/brtest` | 0 | PASS |
| C013 | io-stat | host-sheltie | `xfs_io -r -c stat /local/brtest/retest-20261215-xfsprogs/work/mnt/brtest` | 0 | PASS |
| C014 | spaceman-info | host-sheltie | `xfs_spaceman -c info /local/brtest/retest-20261215-xfsprogs/work/mnt` | 0 | PASS |
| C015 | umount | host-sheltie | `umount /local/brtest/retest-20261215-xfsprogs/work/mnt` | 0 | PASS |
| C016 | repair-check | host-sheltie | `xfs_repair -n /dev/loop0` | 0 | PASS |
| C017 | xfsprogs-artifact-0 | host-sheltie | `sha256sum /usr/sbin/mkfs.xfs` | 0 | PASS |
| C018 | xfsprogs-artifact-1 | host-sheltie | `sha256sum /usr/sbin/xfs_db` | 0 | PASS |
| C019 | xfsprogs-artifact-2 | host-sheltie | `sha256sum /usr/sbin/xfs_io` | 0 | PASS |
| C020 | xfsprogs-artifact-3 | host-sheltie | `sha256sum /usr/sbin/xfs_repair` | 0 | PASS |
| C021 | xfsprogs-artifact-4 | host-sheltie | `sha256sum /usr/sbin/xfs_spaceman` | 0 | PASS |
| C022 | fixture-disk-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" list=$(h losetup -l -n -O NAME,BACK-FILE) \|\| exit 1 while read -r d f _; do   for want in "$@"; do     [ "${f:-}" = "$want" ] \|\| continue     echo "dev $d"     held=$(h ls "/sys/block/${d#/dev/}/holders") \|\| exit 1     while read -r m; do       if [ -n "$m" ]; then         echo "holder $d $m"       fi     done <<HELD $held HELD   done done <<LIST $list LIST exit 0  sh /local/brtest/retest-20261215-xfsprogs/disk/0` | 0 | PASS, 5 attempts from C022 |
| C027 | fixture-work-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" "${2:?}" h rm -rf --one-file-system -- "$1" \|\| exit 1 if exists "$2"; then   h rmdir --ignore-fail-on-non-empty -- "$2" \|\| exit 1 fi  sh /local/brtest/retest-20261215-xfsprogs/work /local/brtest/retest-20261215-xfsprogs` | 0 | PASS, 2 attempts from C027 |
| C029 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C030 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C031 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C032 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C033 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C034 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-0dc558e03f2375b4b` | 0 | INFO |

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
| xfsprogs | 7.3.0 | 7.3.0 (C030) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

