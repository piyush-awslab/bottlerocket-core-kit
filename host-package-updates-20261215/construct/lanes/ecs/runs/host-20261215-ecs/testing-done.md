### Result

**PASS** for `brtest run ecs` (run `host-20261215-ecs`, judge 6) on aws-ecs-4 x86_64 m5.large (ami-02f42bad6d260b12a, i-010c1e6c279c3ed1a, Bottlerocket OS 1.71.0 (aws-ecs-4), kernel 6.18.62).

- `docker-engine-version-25: not applicable on aws-ecs-4`
- `docker-cli-version-25: not applicable on aws-ecs-4`
- `version: docker-cli-25 not checked on aws-ecs-4 (scoped to aws-ecs-2*)`
- `version: docker-engine-25 not checked on aws-ecs-4 (scoped to aws-ecs-2*)`
- `version: ecs-agent expected 1.108.3 observed 1.108.3`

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
| C005 | container-instance | aws-cli-runner | `aws ecs list-container-instances --cluster construct-ecs-warm --filter ec2InstanceId == i-010c1e6c279c3ed1a --region us-west-2 --output json --no-cli-pager` | 0 | PASS |
| C006 | published | aws-cli-runner | `brtest: published values` | 0 | INFO |
| C008 | task-exit | aws-cli-runner | `aws ecs describe-tasks --cluster construct-ecs-warm --tasks arn:aws:ecs:us-west-2:858688938258:task/construct-ecs-warm/a66da3a2939442a6875b60f25a21b2c9 --region us-west-2 --output json --no-cli-pager` | 0 | PASS, 2 attempts from C007 |
| C010 | ecs-exec | aws-cli-runner | `aws ecs execute-command --cluster construct-ecs-warm --task arn:aws:ecs:us-west-2:858688938258:task/construct-ecs-warm/f9cbb2d3f0974a8c8a37192e0004cc3c --interactive --command sh -c 'echo brtest-exec-$(echo 907173f9)' --region us-west-2 --output json --no-cli-pager` | 0 | PASS, 2 attempts from C009 |
| C011 | awsvpc-eni | aws-cli-runner | `aws ecs describe-tasks --cluster construct-ecs-warm --tasks arn:aws:ecs:us-west-2:858688938258:task/construct-ecs-warm/683ad74ef62747fc877ad24d7750e845 --region us-west-2 --output json --no-cli-pager` | 0 | PASS |
| C014 | awsvpc-task | aws-cli-runner | `aws ecs describe-tasks --cluster construct-ecs-warm --tasks arn:aws:ecs:us-west-2:858688938258:task/construct-ecs-warm/683ad74ef62747fc877ad24d7750e845 --region us-west-2 --output json --no-cli-pager` | 0 | PASS, 3 attempts from C012 |
| C015 | docker-engine-version-29 | host-sheltie | `docker version --format {{.Server.Version}}` | 0 | PASS |
| C016 | docker-cli-version-29 | host-sheltie | `docker --version` | 0 | PASS |
| C017 | docker-ps | host-sheltie | `docker ps --format {{.Label "com.amazonaws.ecs.task-arn"}}` | 0 | PASS |
| C018 | docker-init | host-sheltie | `docker run --rm --pull never --init 858688938258.dkr.ecr.us-west-2.amazonaws.com/brtest/probe:al2023-minimal-c64f3b683d01 cat /proc/1/comm` | 0 | PASS |
| C019 | ecs-agent-artifact-0 | host-sheltie | `sha256sum /usr/bin/amazon-ecs-agent` | 0 | PASS |
| C020 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C021 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C022 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C023 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C024 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-010c1e6c279c3ed1a` | 0 | INFO |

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

