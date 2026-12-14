| Lane | AMI | Phase | Verdict | Run exit | Validate | Replay | Residue after cleanup |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pkg-20261214-1-32-smoke-r2 | ami-0d4e565c63d9ef551 | complete | PASS | 0 | 0 | 0 | 7 |
| pkg-20261214-1-32-conformance-r2 | ami-0d4e565c63d9ef551 | complete | PASS | 0 | 0 | 0 | 0 |
| pkg-20261214-1-33-smoke-r2 | ami-0e20ae3a40a17db44 | complete | PASS | 0 | 0 | 0 | 7 |
| pkg-20261214-1-33-conformance-r2 | ami-0e20ae3a40a17db44 | complete | PASS | 0 | 0 | 0 | 0 |
| pkg-20261214-1-34-smoke-r2 | ami-0b3b78284ae3153b6 | complete | PASS | 0 | 0 | 0 | 7 |
| pkg-20261214-1-34-conformance-r2 | ami-0b3b78284ae3153b6 | complete | PASS | 0 | 0 | 0 | 0 |
| pkg-20261214-1-35-smoke-r2 | ami-00defbe1c5cd8f600 | complete | PASS | 0 | 0 | 0 | 7 |
| pkg-20261214-1-35-conformance-r2 | ami-00defbe1c5cd8f600 | complete | PASS | 0 | 0 | 0 | 0 |
| pkg-20261214-1-36-smoke-r2 | ami-0dfe40343a72ed6e3 | complete | PASS | 0 | 0 | 0 | 0 |
| pkg-20261214-1-36-conformance-r2 | ami-0dfe40343a72ed6e3 | complete | PASS | 0 | 0 | 0 | 0 |
| pkg-20261214-1-37-smoke-r2 | ami-0930930b38801c9b0 | complete | PASS | 0 | 0 | 0 | 0 |
| pkg-20261214-1-37-conformance-r2 | ami-0930930b38801c9b0 | complete | PASS | 0 | 0 | 0 | 0 |
| pkg-20261214-signing-r2 | ami-0930930b38801c9b0 | complete | PASS | 0 | 0 | 0 | 0 |

Six AWS x86_64 variants; kube-proxy has build evidence only. Signing verifies local RSA-SHA256, not Roles Anywhere credential exchange. Four binary hashes are measured on primary n1; independent AWS/node-providerID evidence verifies the exact AMI on all three conformance nodes.

Exit 0 for replay means its judgement matches the retained verdict; it does not convert a FAIL to PASS.
A residue exit of 7 may mean discovered residue or an unchecked scope; read that lane's retained output.
