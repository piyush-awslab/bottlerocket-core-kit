### Result

**FAIL** for `brtest run ecs` (run `retest-20261215-ecs`, judge 6) on aws-ecs-4 x86_64 m5.large (ami-03a26adce426a093b, i-01ce26bd6b03a03dd, Bottlerocket OS 1.71.0 (aws-ecs-4), kernel 6.18.62).

- `ecs-exec: exit 255, expected 0`

### Not proven

- `vpc-branch-eni: not tested: needs the account-wide awsvpcTrunking setting, which brtest leaves off (A3)`
- `ecs-eni: not tested: only the ECS agent's netlib platforms call it, and the EC2 agent never uses them (ecs-agent netlib/platform/common_linux.go:819, A4)`
- `vpc-tunnel: not tested: only the ECS agent's netlib platforms call it, and the EC2 agent never uses them (ecs-agent netlib/platform/common_linux.go:893-897, A4)`
- `vpc-bridge: not tested: the EC2 ECS agent never calls it: no agent Go file names it, and awsvpc tasks use vpc-eni or vpc-branch-eni (ecs-agent task_linux.go:322-335, A4)`
- `version of amazon-ecs-cni-plugins (2026.05.0): observed, not asserted`
- `version of amazon-ssm-agent-plugin (amazon-ssm-agent) (3.3.5828.0): observed, not asserted`
- `version of amazon-vpc-cni-plugins (1.3): observed, not asserted`
- `version of docker-cli-29 (29.9.3): observed, not asserted`
- `version of docker-engine-29 (29.9.3): observed, not asserted`
- `version of docker-init (19.03.15): observed, not asserted`

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C005 | container-instance | aws-cli-runner | `aws ecs list-container-instances --cluster construct-ecs-warm --filter ec2InstanceId == i-01ce26bd6b03a03dd --region us-west-2 --output json --no-cli-pager` | 0 | PASS |
| C006 | published | aws-cli-runner | `brtest: published values` | 0 | INFO |
| C008 | task-exit | aws-cli-runner | `aws ecs describe-tasks --cluster construct-ecs-warm --tasks arn:aws:ecs:us-west-2:858688938258:task/construct-ecs-warm/574297d184bb40a08503283c75e10585 --region us-west-2 --output json --no-cli-pager` | 0 | PASS, 2 attempts from C007 |
| C038 | ecs-exec | aws-cli-runner | `aws ecs execute-command --cluster construct-ecs-warm --task arn:aws:ecs:us-west-2:858688938258:task/construct-ecs-warm/8535569ab87c4d43a55400a3bed0c76a --interactive --command sh -c 'echo brtest-exec-$(echo b77e6d4f)' --region us-west-2 --output json --no-cli-pager` | 255 | FAIL (exit 255, expected 0), 30 attempts from C009 |
| C039 | awsvpc-eni | aws-cli-runner | `aws ecs describe-tasks --cluster construct-ecs-warm --tasks arn:aws:ecs:us-west-2:858688938258:task/construct-ecs-warm/67eab15002d5438f916ddf490d4e0c94 --region us-west-2 --output json --no-cli-pager` | 0 | PASS |
| C040 | awsvpc-task | aws-cli-runner | `aws ecs describe-tasks --cluster construct-ecs-warm --tasks arn:aws:ecs:us-west-2:858688938258:task/construct-ecs-warm/67eab15002d5438f916ddf490d4e0c94 --region us-west-2 --output json --no-cli-pager` | 0 | PASS |
| C041 | docker-engine-version-29 | host-sheltie | `docker version --format {{.Server.Version}}` | 0 | PASS |
| C042 | docker-cli-version-29 | host-sheltie | `docker --version` | 0 | PASS |
| C043 | docker-ps | host-sheltie | `docker ps --format {{.Label "com.amazonaws.ecs.task-arn"}}` | 0 | PASS |
| C044 | docker-init | host-sheltie | `docker run --rm --pull never --init 858688938258.dkr.ecr.us-west-2.amazonaws.com/brtest/probe:al2023-minimal-c64f3b683d01 cat /proc/1/comm` | 0 | PASS |
| C045 | ecs-agent-artifact-0 | host-sheltie | `sha256sum /usr/bin/amazon-ecs-agent` | 0 | PASS |
| C046 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C047 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C048 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C049 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C050 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-01ce26bd6b03a03dd` | 0 | INFO |

Output of failed checks is in evidence.json and artifacts/.

### Clean host

Clean-host verdict: PASS.

- Failed units: none.
- Journal, priority err and above: 3 lines, 3 explained by the allowlist, 0 unexplained.
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
  - Explained by `aws-dev-crypt-resize`: systemd-growfs cannot resize the dm-crypt mapping of a LUKS-encrypted data partition at boot ([docs/noise/aws-dev-crypt-resize.md](docs/noise/aws-dev-crypt-resize.md)).
- dmesg, levels 0 to 3 and AVC denials: 2 lines, 2 explained by the allowlist, 0 unexplained.
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
- Allowlist entries that matched nothing: kubelet-unjoined, piix4-smbus-bios-probe, ipmi-si-no-bmc, spcr-access-width, amd-vi-acpihid-uid, aws-dev-agetty-tty1-eio, aws-ecs-3-crypt-resize, efivarfs-blacklisted, retbleed-retpoline-warning, nvidia-nvlink-empty-line.

### Versions

| Package | Expected | Observed | Result |
| :- | :- | :- | :- |
| amazon-ecs-cni-plugins | none | 2026.05.0 (C004) | observed, not asserted |
| amazon-ssm-agent | none | 3.3.5828.0 (C004) | observed, not asserted |
| amazon-vpc-cni-plugins | none | 1.3 (C004) | observed, not asserted |
| docker-cli-29 | none | 29.9.3 (C004) | observed, not asserted |
| docker-engine-29 | none | 29.9.3 (C004) | observed, not asserted |
| docker-init | none | 19.03.15 (C004) | observed, not asserted |
| ecs-agent | 1.108.3 | 1.108.3 (C004) | PASS |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

