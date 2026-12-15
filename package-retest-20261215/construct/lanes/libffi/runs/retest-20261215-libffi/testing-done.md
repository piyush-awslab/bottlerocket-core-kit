### Result

**PASS** for `brtest run libffi` (run `retest-20261215-libffi`, judge 6) on aws-dev x86_64 m5.large (ami-01048391cf9bda61f, i-0e7868838a0cb6e32, Bottlerocket OS 1.71.0 (aws-dev), kernel 6.18.62).

- `version: libffi expected 3.8.3 observed 3.8.3`

### Not proven

Nothing: every declared check, the clean-host rule and every expected version were evaluated.

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | fixture-work-setup | host-sheltie | `mkdir -p -- /local/brtest/retest-20261215-libffi/work /local/brtest/retest-20261215-libffi/work/ld` | 0 | PASS |
| C005 | bind | host-sheltie | `env LD_BIND_NOW=1 LD_DEBUG=bindings LD_DEBUG_OUTPUT=/local/brtest/retest-20261215-libffi/work/ld/b vmware-toolbox-cmd -v` | 1 | PASS |
| C006 | binds-libffi | host-sheltie | `grep -r -l -E to (/(x86_64\|aarch64)-bottlerocket-linux-gnu/sys-root)?/usr/lib/libffi\.so\.[0-9]+ \[0\]: normal symbol .ffi_ /local/brtest/retest-20261215-libffi/work/ld` | 0 | PASS |
| C007 | libffi-artifact-0 | host-sheltie | `sha256sum /usr/lib/libffi.so.8.5.3` | 0 | PASS |
| C008 | fixture-work-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" "${2:?}" h rm -rf --one-file-system -- "$1" \|\| exit 1 if exists "$2"; then   h rmdir --ignore-fail-on-non-empty -- "$2" \|\| exit 1 fi  sh /local/brtest/retest-20261215-libffi/work /local/brtest/retest-20261215-libffi` | 0 | PASS, 2 attempts from C008 |
| C010 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C011 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C012 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C013 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C014 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C015 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-0e7868838a0cb6e32` | 0 | INFO |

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
| libffi | 3.8.3 | 3.8.3 (C011) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

