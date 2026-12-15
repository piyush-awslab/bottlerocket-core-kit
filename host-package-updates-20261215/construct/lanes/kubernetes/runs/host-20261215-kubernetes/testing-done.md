### Result

**PASS** for `brtest run kubernetes` (run `host-20261215-kubernetes`, judge 6) on aws-k8s-1.37 x86_64 m5.large (ami-0393748551873fc42, i-0be638d4b69f6bd81, Bottlerocket OS 1.71.0 (aws-k8s-1.37), kernel 6.18.62).

- `kubelet-version-1-31: not applicable on aws-k8s-1.37`
- `kubelet-version-1-32: not applicable on aws-k8s-1.37`
- `kubelet-version-1-33: not applicable on aws-k8s-1.37`
- `kubelet-version-1-34: not applicable on aws-k8s-1.37`
- `kubelet-version-1-35: not applicable on aws-k8s-1.37`
- `kubelet-version-1-36: not applicable on aws-k8s-1.37`
- `version: kubernetes-1.31 not checked on aws-k8s-1.37 (scoped to aws-k8s-1.31)`
- `version: kubernetes-1.32 not checked on aws-k8s-1.37 (scoped to aws-k8s-1.32)`
- `version: kubernetes-1.33 not checked on aws-k8s-1.37 (scoped to aws-k8s-1.33)`
- `version: kubernetes-1.34 not checked on aws-k8s-1.37 (scoped to aws-k8s-1.34)`
- `version: kubernetes-1.35 not checked on aws-k8s-1.37 (scoped to aws-k8s-1.35)`
- `version: kubernetes-1.36 not checked on aws-k8s-1.37 (scoped to aws-k8s-1.36)`
- `version: ecr-credential-provider-1.31 not checked on aws-k8s-1.37 (scoped to aws-k8s-1.31)`
- `version: ecr-credential-provider-1.32 not checked on aws-k8s-1.37 (scoped to aws-k8s-1.32)`
- `version: ecr-credential-provider-1.33 not checked on aws-k8s-1.37 (scoped to aws-k8s-1.33)`
- `version: ecr-credential-provider-1.34 not checked on aws-k8s-1.37 (scoped to aws-k8s-1.34)`
- `version: ecr-credential-provider-1.35 not checked on aws-k8s-1.37 (scoped to aws-k8s-1.35)`
- `version: ecr-credential-provider-1.36 not checked on aws-k8s-1.37 (scoped to aws-k8s-1.36)`
- `version: pigz not checked on x86_64 (scoped to aarch64)`
- `version: ecr-credential-provider-1.37 expected 1.37.1 observed 1.37.1`
- `version: kubelet-1.37 (kubernetes-1.37) expected 1.37.1 observed 1.37.1`

### Not proven

- `version of aws-signing-helper (1.8.7): observed, not asserted`
- `version of containerd-2.3 (2.3.8): observed, not asserted`
- `version of runc (1.4.4): observed, not asserted`

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C005 | fixture-work-setup | host-sheltie | `mkdir -p -- /local/brtest/host-20261215-kubernetes/work` | 0 | PASS, 2 attempts from C005 |
| C007 | cluster-access | kubectl-runner | `kubectl-1.37 --request-timeout=60s auth can-i list nodes` | 0 | PASS |
| C008 | node-ready | kubectl-runner | `kubectl-1.37 --request-timeout=60s get node/ip-10-1-14-161.us-west-2.compute.internal -o json` | 0 | PASS |
| C009 | published | aws-cli-runner | `brtest: published values` | 0 | INFO |
| C010 | kubelet-version-1-37 | kubectl-runner | `kubectl-1.37 --request-timeout=60s get node ip-10-1-14-161.us-west-2.compute.internal -o jsonpath={.status.nodeInfo.kubeletVersion}` | 0 | PASS |
| C013 | pod-runs | kubectl-runner | `kubectl-1.37 --request-timeout=60s get pod brtest-2ad6004f-probe -n brtest-2ad6004f -o json` | 0 | PASS, 3 attempts from C011 |
| C014 | pod-log | kubectl-runner | `kubectl-1.37 --request-timeout=60s logs brtest-2ad6004f-probe -n brtest-2ad6004f` | 0 | PASS |
| C015 | ecr-pull | kubectl-runner | `kubectl-1.37 --request-timeout=60s get pod brtest-2ad6004f-probe -n brtest-2ad6004f -o json` | 0 | PASS |
| C016 | containerd-version | host-sheltie | `containerd --version` | 0 | PASS |
| C017 | runc-version | host-sheltie | `runc --version` | 0 | PASS |
| C018 | signing-helper-version | host-sheltie | `aws_signing_helper version` | 0 | PASS |
| C019 | gunzip | host-sheltie | `igzip -d -c /local/brtest/host-20261215-kubernetes/work/data.gz` | 0 | PASS |
| C020 | fixture-work-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" "${2:?}" h rm -rf --one-file-system -- "$1" \|\| exit 1 if exists "$2"; then   h rmdir --ignore-fail-on-non-empty -- "$2" \|\| exit 1 fi  sh /local/brtest/host-20261215-kubernetes/work /local/brtest/host-20261215-kubernetes` | 0 | PASS, 2 attempts from C020 |
| C022 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C023 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C024 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C025 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C026 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-0be638d4b69f6bd81` | 0 | INFO |

C011 `pod-runs` (FAIL):

stdout, 6712 bytes, sha256 `aa7227fed33e8e3c79ba04710142aeb80dc8030471d0e86aaf2ac8817839c5d3`:

```
{
    "apiVersion": "v1",
    "kind": "Pod",
    "metadata": {
        "creationTimestamp": "2026-12-15T02:39:51Z",
        "generation": 1,
        "labels": {
            "brtest": "1",
            "brtest.play/expires-at": "20261215T083813Z",
            "play-run": "host-20261215-kubernetes",
            "topology.kubernetes.io/region": "us-west-2",
            "topology.kubernetes.io/zone": "us-west-2a"
        },
        "name": "brtest-2ad6004f-probe",
        "namespace": "brtest-2ad6004f",
        "resourceVersion": "14465752",
        "uid": "8f576162-cc1f-489c-b0f6-c5a744d6ae24"
    },
    "spec": {
        "containers": [
[... 151 lines omitted ...]
                        "name": "kube-api-access-kv4xv",
                        "readOnly": true,
                        "recursiveReadOnly": "Disabled"
                    }
                ]
            }
        ],
        "hostIP": "10.1.14.161",
        "hostIPs": [
            {
                "ip": "10.1.14.161"
            }
        ],
        "observedGeneration": 1,
        "phase": "Pending",
        "qosClass": "BestEffort",
        "resources": {},
        "startTime": "2026-12-15T02:39:51Z"
    }
}
```


C012 `pod-runs` (FAIL):

stdout, 7548 bytes, sha256 `c557aeb374c795e4e2bfcec7f6907a8b6571bdbe9e29562a586c54442bc376a4`:

```
{
    "apiVersion": "v1",
    "kind": "Pod",
    "metadata": {
        "creationTimestamp": "2026-12-15T02:39:51Z",
        "generation": 1,
        "labels": {
            "brtest": "1",
            "brtest.play/expires-at": "20261215T083813Z",
            "play-run": "host-20261215-kubernetes",
            "topology.kubernetes.io/region": "us-west-2",
            "topology.kubernetes.io/zone": "us-west-2a"
        },
        "name": "brtest-2ad6004f-probe",
        "namespace": "brtest-2ad6004f",
        "resourceVersion": "14465771",
        "uid": "8f576162-cc1f-489c-b0f6-c5a744d6ae24"
    },
    "spec": {
        "containers": [
[... 171 lines omitted ...]
        ],
        "hostIP": "10.1.14.161",
        "hostIPs": [
            {
                "ip": "10.1.14.161"
            }
        ],
        "observedGeneration": 1,
        "phase": "Running",
        "podIP": "10.1.4.157",
        "podIPs": [
            {
                "ip": "10.1.4.157"
            }
        ],
        "qosClass": "BestEffort",
        "resources": {},
        "startTime": "2026-12-15T02:39:51Z"
    }
}
```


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
| aws-signing-helper | none | 1.8.7 (C004) | observed, not asserted |
| containerd-2.3 | none | 2.3.8 (C004) | observed, not asserted |
| ecr-credential-provider-1.37 | 1.37.1 | 1.37.1 (C004) | PASS |
| kubernetes-1.37 | 1.37.1 | 1.37.1 (C004) | PASS |
| runc | none | 1.4.4 (C004) | observed, not asserted |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

