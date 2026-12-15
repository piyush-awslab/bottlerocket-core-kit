### Result

**PASS** for `brtest run kubernetes` (run `retest-20261215-kubernetes-1-35`, judge 6) on aws-k8s-1.35 x86_64 m5.large (ami-0ffab138e89f35610, i-0fdaf14e341766201, Bottlerocket OS 1.71.0 (aws-k8s-1.35), kernel 6.12.115).

- `kubelet-version-1-31: not applicable on aws-k8s-1.35`
- `kubelet-version-1-32: not applicable on aws-k8s-1.35`
- `kubelet-version-1-33: not applicable on aws-k8s-1.35`
- `kubelet-version-1-34: not applicable on aws-k8s-1.35`
- `kubelet-version-1-36: not applicable on aws-k8s-1.35`
- `kubelet-version-1-37: not applicable on aws-k8s-1.35`
- `version: kubernetes-1.31 not checked on aws-k8s-1.35 (scoped to aws-k8s-1.31)`
- `version: kubernetes-1.32 not checked on aws-k8s-1.35 (scoped to aws-k8s-1.32)`
- `version: kubernetes-1.33 not checked on aws-k8s-1.35 (scoped to aws-k8s-1.33)`
- `version: kubernetes-1.34 not checked on aws-k8s-1.35 (scoped to aws-k8s-1.34)`
- `version: kubernetes-1.36 not checked on aws-k8s-1.35 (scoped to aws-k8s-1.36)`
- `version: kubernetes-1.37 not checked on aws-k8s-1.35 (scoped to aws-k8s-1.37)`
- `version: ecr-credential-provider-1.31 not checked on aws-k8s-1.35 (scoped to aws-k8s-1.31)`
- `version: ecr-credential-provider-1.32 not checked on aws-k8s-1.35 (scoped to aws-k8s-1.32)`
- `version: ecr-credential-provider-1.33 not checked on aws-k8s-1.35 (scoped to aws-k8s-1.33)`
- `version: ecr-credential-provider-1.34 not checked on aws-k8s-1.35 (scoped to aws-k8s-1.34)`
- `version: ecr-credential-provider-1.36 not checked on aws-k8s-1.35 (scoped to aws-k8s-1.36)`
- `version: ecr-credential-provider-1.37 not checked on aws-k8s-1.35 (scoped to aws-k8s-1.37)`
- `version: pigz not checked on x86_64 (scoped to aarch64)`
- `version: aws-iam-authenticator expected 0.7.25 observed 0.7.25`
- `version: aws-signing-helper expected 1.8.7 observed 1.8.7`
- `version: ecr-credential-provider-1.35 expected 1.35.3 observed 1.35.3`
- `version: kubelet-1.35 (kubernetes-1.35) expected 1.35.9 observed 1.35.9`

### Not proven

- `version of containerd-2.3 (2.3.8): observed, not asserted`
- `version of runc (1.4.4): observed, not asserted`

### Checks

| ID | Check | Context | Command | Exit | Verdict |
| :- | :- | :- | :- | :- | :- |
| C001 | boot-finished | host-sheltie | `systemctl is-system-running --wait` | 0 | PASS |
| C002 | os | control-container | `apiclient get os` | 0 | INFO |
| C003 | settings-kubernetes | control-container | `apiclient get settings.kubernetes` | 0 | INFO |
| C004 | inventory | host-sheltie | `cat /usr/share/bottlerocket/application-inventory.json` | 0 | PASS |
| C005 | fixture-work-setup | host-sheltie | `mkdir -p -- /local/brtest/retest-20261215-kubernetes-1-35/work` | 0 | PASS, 2 attempts from C005 |
| C007 | cluster-access | kubectl-runner | `kubectl-1.35 --request-timeout=60s auth can-i list nodes` | 0 | PASS |
| C008 | node-ready | kubectl-runner | `kubectl-1.35 --request-timeout=60s get node/ip-10-1-7-90.us-west-2.compute.internal -o json` | 0 | PASS |
| C009 | published | aws-cli-runner | `brtest: published values` | 0 | INFO |
| C010 | kubelet-version-1-35 | kubectl-runner | `kubectl-1.35 --request-timeout=60s get node ip-10-1-7-90.us-west-2.compute.internal -o jsonpath={.status.nodeInfo.kubeletVersion}` | 0 | PASS |
| C012 | pod-runs | kubectl-runner | `kubectl-1.35 --request-timeout=60s get pod brtest-6c149e26-probe -n brtest-6c149e26 -o json` | 0 | PASS, 2 attempts from C011 |
| C013 | pod-log | kubectl-runner | `kubectl-1.35 --request-timeout=60s logs brtest-6c149e26-probe -n brtest-6c149e26` | 0 | PASS |
| C014 | ecr-pull | kubectl-runner | `kubectl-1.35 --request-timeout=60s get pod brtest-6c149e26-probe -n brtest-6c149e26 -o json` | 0 | PASS |
| C015 | containerd-version | host-sheltie | `containerd --version` | 0 | PASS |
| C016 | runc-version | host-sheltie | `runc --version` | 0 | PASS |
| C017 | signing-helper-version | host-sheltie | `aws_signing_helper version` | 0 | PASS |
| C018 | gunzip | host-sheltie | `igzip -d -c /local/brtest/retest-20261215-kubernetes-1-35/work/data.gz` | 0 | PASS |
| C019 | kubernetes-1-35-artifact-0 | host-sheltie | `sha256sum /usr/bin/kubelet` | 0 | PASS |
| C020 | ecr-credential-provider-1-35-artifact-0 | host-sheltie | `sha256sum /usr/libexec/kubernetes/kubelet/plugins/ecr-credential-provider` | 0 | PASS |
| C021 | aws-iam-authenticator-artifact-0 | host-sheltie | `sha256sum /usr/bin/aws-iam-authenticator` | 0 | PASS |
| C022 | aws-signing-helper-artifact-0 | host-sheltie | `sha256sum /usr/bin/aws_signing_helper` | 0 | PASS |
| C023 | fixture-work-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" "${2:?}" h rm -rf --one-file-system -- "$1" \|\| exit 1 if exists "$2"; then   h rmdir --ignore-fail-on-non-empty -- "$2" \|\| exit 1 fi  sh /local/brtest/retest-20261215-kubernetes-1-35/work /local/brtest/retest-20261215-kubernetes-1-35` | 0 | PASS, 2 attempts from C023 |
| C025 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C026 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C027 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C028 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C029 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-0fdaf14e341766201` | 0 | INFO |

C011 `pod-runs` (FAIL):

stdout, 6688 bytes, sha256 `c41da8df0a4c654561e50d8d95840ca87578cba79a43f69f82e73d0705996cd1`:

```
{
    "apiVersion": "v1",
    "kind": "Pod",
    "metadata": {
        "creationTimestamp": "2026-12-15T05:00:53Z",
        "generation": 1,
        "labels": {
            "brtest": "1",
            "brtest.play/expires-at": "20261215T105726Z",
            "play-run": "retest-20261215-kubernetes-1-35",
            "topology.kubernetes.io/region": "us-west-2",
            "topology.kubernetes.io/zone": "us-west-2a"
        },
        "name": "brtest-6c149e26-probe",
        "namespace": "brtest-6c149e26",
        "resourceVersion": "13404008",
        "uid": "a2ddfed7-ef88-4208-a73c-e5ccabac03a8"
    },
    "spec": {
        "containers": [
[... 150 lines omitted ...]
                        "mountPath": "/var/run/secrets/kubernetes.io/serviceaccount",
                        "name": "kube-api-access-6rs2x",
                        "readOnly": true,
                        "recursiveReadOnly": "Disabled"
                    }
                ]
            }
        ],
        "hostIP": "10.1.7.90",
        "hostIPs": [
            {
                "ip": "10.1.7.90"
            }
        ],
        "observedGeneration": 1,
        "phase": "Pending",
        "qosClass": "BestEffort",
        "startTime": "2026-12-15T05:00:53Z"
    }
}
```


### Clean host

Clean-host verdict: PASS.

- Failed units: none.
- Journal, priority err and above: 4 lines, 4 explained by the allowlist, 0 unexplained.
  - Explained by `retbleed-retpoline-warning`: kernels 6.1 and 6.12 log this at err level on an Intel CPU whose Spectre v2 mitigation is retpolines ([docs/noise/retbleed-retpoline-warning.md](docs/noise/retbleed-retpoline-warning.md)).
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
- dmesg, levels 0 to 3 and AVC denials: 4 lines, 4 explained by the allowlist, 0 unexplained.
  - Explained by `retbleed-retpoline-warning`: kernels 6.1 and 6.12 log this at err level on an Intel CPU whose Spectre v2 mitigation is retpolines ([docs/noise/retbleed-retpoline-warning.md](docs/noise/retbleed-retpoline-warning.md)).
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
- Allowlist entries that matched nothing: kubelet-unjoined, piix4-smbus-bios-probe, ipmi-si-no-bmc, spcr-access-width, amd-vi-acpihid-uid, aws-dev-crypt-resize, aws-dev-agetty-tty1-eio, aws-ecs-3-crypt-resize, efivarfs-blacklisted, nvidia-nvlink-empty-line.

### Versions

| Package | Expected | Observed | Result |
| :- | :- | :- | :- |
| aws-iam-authenticator | 0.7.25 | 0.7.25 (C004) | PASS |
| aws-signing-helper | 1.8.7 | 1.8.7 (C004) | PASS |
| containerd-2.3 | none | 2.3.8 (C004) | observed, not asserted |
| ecr-credential-provider-1.35 | 1.35.3 | 1.35.3 (C004) | PASS |
| kubernetes-1.35 | 1.35.9 | 1.35.9 (C004) | PASS |
| runc | none | 1.4.4 (C004) | observed, not asserted |

### Control

Not a control run.

### Residue

None: discovery by tag found no resource left by this run.

