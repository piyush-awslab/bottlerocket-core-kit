### Result

**PASS** for `brtest run kubernetes` (run `pkg-20261214-1-33-smoke-r2`, judge 6) on aws-k8s-1.33 x86_64 m5.large (ami-0e20ae3a40a17db44, i-06e17a5b5c5887bba, Bottlerocket OS 1.71.0 (aws-k8s-1.33), kernel 6.12.115).

- `kubelet-version-1-31: not applicable on aws-k8s-1.33`
- `kubelet-version-1-32: not applicable on aws-k8s-1.33`
- `kubelet-version-1-34: not applicable on aws-k8s-1.33`
- `kubelet-version-1-35: not applicable on aws-k8s-1.33`
- `kubelet-version-1-36: not applicable on aws-k8s-1.33`
- `kubelet-version-1-37: not applicable on aws-k8s-1.33`
- `version: kubernetes-1.31 not checked on aws-k8s-1.33 (scoped to aws-k8s-1.31)`
- `version: kubernetes-1.32 not checked on aws-k8s-1.33 (scoped to aws-k8s-1.32)`
- `version: kubernetes-1.34 not checked on aws-k8s-1.33 (scoped to aws-k8s-1.34)`
- `version: kubernetes-1.35 not checked on aws-k8s-1.33 (scoped to aws-k8s-1.35)`
- `version: kubernetes-1.36 not checked on aws-k8s-1.33 (scoped to aws-k8s-1.36)`
- `version: kubernetes-1.37 not checked on aws-k8s-1.33 (scoped to aws-k8s-1.37)`
- `version: ecr-credential-provider-1.31 not checked on aws-k8s-1.33 (scoped to aws-k8s-1.31)`
- `version: ecr-credential-provider-1.32 not checked on aws-k8s-1.33 (scoped to aws-k8s-1.32)`
- `version: ecr-credential-provider-1.34 not checked on aws-k8s-1.33 (scoped to aws-k8s-1.34)`
- `version: ecr-credential-provider-1.35 not checked on aws-k8s-1.33 (scoped to aws-k8s-1.35)`
- `version: ecr-credential-provider-1.36 not checked on aws-k8s-1.33 (scoped to aws-k8s-1.36)`
- `version: ecr-credential-provider-1.37 not checked on aws-k8s-1.33 (scoped to aws-k8s-1.37)`
- `version: pigz not checked on x86_64 (scoped to aarch64)`
- `version: aws-iam-authenticator expected 0.7.25 observed 0.7.25`
- `version: aws-signing-helper expected 1.8.7 observed 1.8.7`
- `version: ecr-credential-provider-1.33 expected 1.33.4 observed 1.33.4`
- `version: kubelet-1.33 (kubernetes-1.33) expected 1.33.13 observed 1.33.13`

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
| C005 | fixture-work-setup | host-sheltie | `mkdir -p -- /local/brtest/pkg-20261214-1-33-smoke-r2/work` | 0 | PASS, 2 attempts from C005 |
| C007 | cluster-access | kubectl-runner | `kubectl-1.33 --request-timeout=60s auth can-i list nodes` | 0 | PASS |
| C008 | node-ready | kubectl-runner | `kubectl-1.33 --request-timeout=60s get node/ip-10-1-2-148.us-west-2.compute.internal -o json` | 0 | PASS |
| C009 | published | aws-cli-runner | `brtest: published values` | 0 | INFO |
| C010 | kubelet-version-1-33 | kubectl-runner | `kubectl-1.33 --request-timeout=60s get node ip-10-1-2-148.us-west-2.compute.internal -o jsonpath={.status.nodeInfo.kubeletVersion}` | 0 | PASS |
| C012 | pod-runs | kubectl-runner | `kubectl-1.33 --request-timeout=60s get pod brtest-de9f6d17-probe -n brtest-de9f6d17 -o json` | 0 | PASS, 2 attempts from C011 |
| C013 | pod-log | kubectl-runner | `kubectl-1.33 --request-timeout=60s logs brtest-de9f6d17-probe -n brtest-de9f6d17` | 0 | PASS |
| C014 | ecr-pull | kubectl-runner | `kubectl-1.33 --request-timeout=60s get pod brtest-de9f6d17-probe -n brtest-de9f6d17 -o json` | 0 | PASS |
| C015 | containerd-version | host-sheltie | `containerd --version` | 0 | PASS |
| C016 | runc-version | host-sheltie | `runc --version` | 0 | PASS |
| C017 | signing-helper-version | host-sheltie | `aws_signing_helper version` | 0 | PASS |
| C018 | gunzip | host-sheltie | `igzip -d -c /local/brtest/pkg-20261214-1-33-smoke-r2/work/data.gz` | 0 | PASS |
| C019 | kubelet-binary-sha256 | host-sheltie | `sha256sum /usr/bin/kubelet` | 0 | PASS |
| C020 | ecr-provider-binary-sha256 | host-sheltie | `sha256sum /usr/libexec/kubernetes/kubelet/plugins/ecr-credential-provider` | 0 | PASS |
| C021 | signing-helper-binary-sha256 | host-sheltie | `sha256sum /usr/bin/aws_signing_helper` | 0 | PASS |
| C022 | iam-authenticator-binary-sha256 | host-sheltie | `sha256sum /usr/bin/aws-iam-authenticator` | 0 | PASS |
| C023 | fixture-work-teardown | control-container | `sh -c # shellcheck disable=SC2329 # shared helpers; not every script calls each set -u h() {   apiclient exec admin sheltie -- /usr/bin/env PATH=/usr/sbin:/usr/bin:/sbin:/bin "$@" </dev/null } has_line() {   case " $1 " in     *" $2 "*) return 0 ;;   esac   return 1 } exists() {   out=$(h ls -d -- "$1" 2>&1)   case $? in     0) return 0 ;;     2) return 1 ;;   esac   echo "cannot tell whether $1 exists: $out" >&2   exit 1 } : "${1:?}" "${2:?}" h rm -rf --one-file-system -- "$1" \|\| exit 1 if exists "$2"; then   h rmdir --ignore-fail-on-non-empty -- "$2" \|\| exit 1 fi  sh /local/brtest/pkg-20261214-1-33-smoke-r2/work /local/brtest/pkg-20261214-1-33-smoke-r2` | 0 | PASS, 2 attempts from C023 |
| C025 | kernel | host-sheltie | `uname -r` | 0 | INFO |
| C026 | failed-units | host-sheltie | `systemctl list-units --failed --no-legend --plain` | 0 | PASS |
| C027 | journal-errors | host-sheltie | `journalctl -b -p err -o json --no-pager` | 0 | PASS |
| C028 | dmesg | host-sheltie | `dmesg -r` | 0 | PASS |
| C029 | instance | aws-cli-runner | `ec2:DescribeInstances --instance-ids i-06e17a5b5c5887bba` | 0 | INFO |

C011 `pod-runs` (FAIL):

stdout, 6333 bytes, sha256 `653b3c94da1af22eebda579045c1db4f5c16adc55bac954476fe7a742c792e5e`:

```
{
    "apiVersion": "v1",
    "kind": "Pod",
    "metadata": {
        "creationTimestamp": "2026-12-14T20:54:49Z",
        "generation": 1,
        "labels": {
            "brtest": "1",
            "brtest.play/expires-at": "20261215T025310Z",
            "play-run": "pkg-20261214-1-33-smoke-r2"
        },
        "name": "brtest-de9f6d17-probe",
        "namespace": "brtest-de9f6d17",
        "resourceVersion": "13327662",
        "uid": "59cef9cb-2e09-41b2-a9b0-3cb45d1c0851"
    },
    "spec": {
        "containers": [
            {
                "command": [
[... 142 lines omitted ...]
                    {
                        "mountPath": "/var/run/secrets/kubernetes.io/serviceaccount",
                        "name": "kube-api-access-h8f8p",
                        "readOnly": true,
                        "recursiveReadOnly": "Disabled"
                    }
                ]
            }
        ],
        "hostIP": "10.1.2.148",
        "hostIPs": [
            {
                "ip": "10.1.2.148"
            }
        ],
        "phase": "Pending",
        "qosClass": "BestEffort",
        "startTime": "2026-12-14T20:54:49Z"
    }
}
```


### Clean host

Clean-host verdict: PASS.

- Failed units: none.
- Journal, priority err and above: 4 lines, 4 explained by the allowlist, 0 unexplained.
  - Explained by `retbleed-retpoline-warning`: kernels 6.1 and 6.12 log this at err level on an Intel CPU whose Spectre v2 mitigation is retpolines ([docs/noise/retbleed-retpoline-warning.md](docs/noise/retbleed-retpoline-warning.md)).
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
- dmesg, levels 0 to 3 and AVC denials: 4 lines, 4 explained by the allowlist, 0 unexplained.
  - Explained by `retbleed-retpoline-warning`: kernels 6.1 and 6.12 log this at err level on an Intel CPU whose Spectre v2 mitigation is retpolines ([docs/noise/retbleed-retpoline-warning.md](docs/noise/retbleed-retpoline-warning.md)).
  - Explained by `piix4-smbus-uninitialized`: the EC2 x86_64 virtual chipset exposes a PIIX4 SMBus with no base address ([docs/noise/piix4-smbus-uninitialized.md](docs/noise/piix4-smbus-uninitialized.md)).
  - Explained by `i8042-blacklisted`: Bottlerocket's AWS kernels set kernel.module_blacklist = i8042 (bootconfig-aws.conf) ([docs/noise/i8042-blacklisted.md](docs/noise/i8042-blacklisted.md)).
- Allowlist entries that matched nothing: kubelet-unjoined, piix4-smbus-bios-probe, ipmi-si-no-bmc, spcr-access-width, amd-vi-acpihid-uid, aws-dev-crypt-resize, aws-dev-agetty-tty1-eio, aws-ecs-3-crypt-resize, efivarfs-blacklisted, nvidia-nvlink-empty-line.

### Versions

| Package | Expected | Observed | Result |
| :- | :- | :- | :- |
| aws-iam-authenticator | 0.7.25 | 0.7.25 (C004) | PASS |
| aws-signing-helper | 1.8.7 | 1.8.7 (C004) | PASS |
| containerd-2.3 | none | 2.3.8 (C004) | observed, not asserted |
| ecr-credential-provider-1.33 | 1.33.4 | 1.33.4 (C004) | PASS |
| kubernetes-1.33 | 1.33.13 | 1.33.13 (C004) | PASS |
| runc | none | 1.4.4 (C004) | observed, not asserted |

### Control

Not a control run.

### Residue

Clean: no resource that brtest deletes was left. Reported, never deleted by brtest:

- `NodeObject ip-10-1-2-148.us-west-2.compute.internal`

