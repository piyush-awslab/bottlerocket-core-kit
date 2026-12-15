### Result

**PASS** for `brtest run libtss2` (run `retest-20261215-libtss2`, judge 6) on aws-mantle-1 x86_64 m5.large (ami-0b4664d988ff2fb06, i-042dfb73d3abcb193, Bottlerocket OS 1.71.0 (aws-mantle-1), kernel 6.18.62).

- `version: libtss2 expected 4.2.3 observed 4.2.3`

### Not proven

Nothing: every declared check, the clean-host rule and every expected version were evaluated.

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | fixture-work-setup | host-sheltie | `mkdir -p -- /local/brtest/retest-20261215-libtss2/work /local/brtest/retest-20261215-libtss2/work/ld` | 0 | PASS |
| C005 | getcap | host-sheltie | `env LD_BIND_NOW=1 LD_DEBUG=bindings LD_DEBUG_OUTPUT=/local/brtest/retest-20261215-libtss2/work/ld/b tpm2_getcap -T device:/dev/tpmrm0 properties-fixed` | 0 | PASS |
| C006 | binds-esys | host-sheltie | `grep -r -l -E to (/(x86_64\|aarch64)-bottlerocket-linux-gnu/sys-root)?/usr/lib/libtss2-esys\.so\.[0-9]+ \[0\]: normal symbol .Esys_ /local/brtest/retest-20261215-libtss2/work/ld` | 0 | PASS |
| C007 | binds-sys | host-sheltie | `grep -r -l -E to (/(x86_64\|aarch64)-bottlerocket-linux-gnu/sys-root)?/usr/lib/libtss2-sys\.so\.[0-9]+ \[0\]: normal symbol .Tss2_Sys_ /local/brtest/retest-20261215-libtss2/work/ld` | 0 | PASS |
| C008 | binds-mu | host-sheltie | `grep -r -l -E to (/(x86_64\|aarch64)-bottlerocket-linux-gnu/sys-root)?/usr/lib/libtss2-mu\.so\.[0-9]+ \[0\]: normal symbol .Tss2_MU_ /local/brtest/retest-20261215-libtss2/work/ld` | 0 | PASS |
| C009 | binds-rc | host-sheltie | `grep -r -l -E to (/(x86_64\|aarch64)-bottlerocket-linux-gnu/sys-root)?/usr/lib/libtss2-rc\.so\.[0-9]+ \[0\]: normal symbol .Tss2_RC_ /local/brtest/retest-20261215-libtss2/work/ld` | 0 | PASS |
| C010 | binds-tctildr | host-sheltie | `grep -r -l -E to (/(x86_64\|aarch64)-bottlerocket-linux-gnu/sys-root)?/usr/lib/libtss2-tctildr\.so\.[0-9]+ \[0\]: normal symbol .Tss2_TctiLdr_ /local/brtest/retest-20261215-libtss2/work/ld` | 0 | PASS |
| C011 | loads-tcti-device | host-sheltie | `grep -r -l -E binding file (/(x86_64\|aarch64)-bottlerocket-linux-gnu/sys-root)?/usr/lib/libtss2-tcti-device\.so\.[0-9]+ \[0\] to  /local/brtest/retest-20261215-libtss2/work/ld` | 0 | PASS |
| C012 | libtss2-artifact-0 | host-sheltie | `sha256sum /usr/lib/libtss2-esys.so.0.0.1` | 0 | PASS |
| C013 | libtss2-artifact-1 | host-sheltie | `sha256sum /usr/lib/libtss2-mu.so.0.0.1` | 0 | PASS |
| C014 | libtss2-artifact-2 | host-sheltie | `sha256sum /usr/lib/libtss2-rc.so.0.0.0` | 0 | PASS |
| C015 | libtss2-artifact-3 | host-sheltie | `sha256sum /usr/lib/libtss2-sys.so.1.0.1` | 0 | PASS |
| C016 | libtss2-artifact-4 | host-sheltie | `sha256sum /usr/lib/libtss2-tcti-device.so.0.0.0` | 0 | PASS |
| C017 | libtss2-artifact-5 | host-sheltie | `sha256sum /usr/lib/libtss2-tctildr.so.0.0.0` | 0 | PASS |
| C018 | fixture-work-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" "${2:?}" h rm -rf --one-file-system -- "$1" \|\| exit 1 if exists "$2"; then   h rmdir --ignore-fail-on-non-empty -- "$2" \|\| exit 1 fi  sh /local/brtest/retest-20261215-libtss2/work /local/brtest/retest-20261215-libtss2` | 0 | PASS, 2 attempts from C018 |
| C020 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C021 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C022 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C023 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C024 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C025 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-042dfb73d3abcb193` | 0 | INFO |

### Clean host

Clean-host verdict: PASS.

- Failed units: none.
- Journal, priority err and above: 3 lines, 3 explained by the allowlist, 0 unexplained.
  - Explained by `efivarfs-blacklisted`: the uki image's module-integrity bootconfig sets kernel.module_blacklist = binfmt_misc,efivarfs,i8042 ([docs/noise/efivarfs-blacklisted.md](docs/noise/efivarfs-blacklisted.md)).
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
- dmesg, levels 0 to 3 and AVC denials: 3 lines, 3 explained by the allowlist, 0 unexplained.
  - Explained by `efivarfs-blacklisted`: the uki image's module-integrity bootconfig sets kernel.module_blacklist = binfmt_misc,efivarfs,i8042 ([docs/noise/efivarfs-blacklisted.md](docs/noise/efivarfs-blacklisted.md)).
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
- Allowlist entries that matched nothing: kubelet-unjoined, piix4-smbus-bios-probe, ipmi-si-no-bmc, spcr-access-width, amd-vi-acpihid-uid, aws-dev-crypt-resize, aws-dev-agetty-tty1-eio, aws-ecs-3-crypt-resize, retbleed-retpoline-warning, nvidia-nvlink-empty-line.

### Versions

| Package | Expected | Observed | Result |
| :- | :- | :- | :- |
| libtss2 | 4.2.3 | 4.2.3 (C021) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

