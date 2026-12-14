### Result

**PASS** for `brtest run aws-signing-helper` (run `pkg-20261214-signing-r2`, judge 6) on aws-k8s-1.37 x86_64 m5.large (ami-0930930b38801c9b0, i-0f6d119820e79303d, Bottlerocket OS 1.71.0 (aws-k8s-1.37), kernel 6.18.62).

- `version: aws-iam-authenticator expected 0.7.25 observed 0.7.25`
- `version: aws-signing-helper expected 1.8.7 observed 1.8.7`

### Not proven

Nothing: every declared check, the clean-host rule and every expected version were evaluated.

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | fixture-work-setup | host-sheltie | `mkdir -p -- /local/brtest/pkg-20261214-signing-r2/work` | 0 | PASS, 3 attempts from C004 |
| C007 | signing-helper-version | host-sheltie | `aws_signing_helper version` | 0 | PASS |
| C008 | rsa-sha256-signature | host-sheltie | `aws_signing_helper sign-string --private-key /local/brtest/pkg-20261214-signing-r2/work/test-key.pem --certificate /local/brtest/pkg-20261214-signing-r2/work/test-cert.pem --digest SHA256 --format text` | 0 | PASS |
| C009 | kubelet-binary-sha256 | host-sheltie | `sha256sum /usr/bin/kubelet` | 0 | PASS |
| C010 | ecr-provider-binary-sha256 | host-sheltie | `sha256sum /usr/libexec/kubernetes/kubelet/plugins/ecr-credential-provider` | 0 | PASS |
| C011 | signing-helper-binary-sha256 | host-sheltie | `sha256sum /usr/bin/aws_signing_helper` | 0 | PASS |
| C012 | iam-authenticator-binary-sha256 | host-sheltie | `sha256sum /usr/bin/aws-iam-authenticator` | 0 | PASS |
| C013 | fixture-work-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" "${2:?}" h rm -rf --one-file-system -- "$1" \|\| exit 1 if exists "$2"; then   h rmdir --ignore-fail-on-non-empty -- "$2" \|\| exit 1 fi  sh /local/brtest/pkg-20261214-signing-r2/work /local/brtest/pkg-20261214-signing-r2` | 0 | PASS, 2 attempts from C013 |
| C015 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C016 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C017 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C018 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C019 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C020 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-0f6d119820e79303d` | 0 | INFO |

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
| aws-iam-authenticator | 0.7.25 | 0.7.25 (C016) | PASS |
| aws-signing-helper | 1.8.7 | 1.8.7 (C016) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

