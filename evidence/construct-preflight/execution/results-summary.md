| Lane | AMI | Phase | Verdict | Run exit | Validate | Replay | Residue after cleanup |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pkg-20261214-1-32-smoke | ami-0d4e565c63d9ef551 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |
| pkg-20261214-1-32-conformance | ami-0d4e565c63d9ef551 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |
| pkg-20261214-1-33-smoke | ami-0e20ae3a40a17db44 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |
| pkg-20261214-1-33-conformance | ami-0e20ae3a40a17db44 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |
| pkg-20261214-1-34-smoke | ami-0b3b78284ae3153b6 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |
| pkg-20261214-1-34-conformance | ami-0b3b78284ae3153b6 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |
| pkg-20261214-1-35-smoke | ami-00defbe1c5cd8f600 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |
| pkg-20261214-1-35-conformance | ami-00defbe1c5cd8f600 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |
| pkg-20261214-1-36-smoke | ami-0dfe40343a72ed6e3 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |
| pkg-20261214-1-36-conformance | ami-0dfe40343a72ed6e3 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |
| pkg-20261214-1-37-smoke | ami-0930930b38801c9b0 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |
| pkg-20261214-1-37-conformance | ami-0930930b38801c9b0 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |
| pkg-20261214-signing | ami-0930930b38801c9b0 | complete | REFUSED / NOT RUN | 6 | pending | pending | 7 |

Six AWS x86_64 variants; kube-proxy has build evidence only. Signing verifies local RSA-SHA256, not Roles Anywhere credential exchange.

Exit 0 for replay means its judgement matches the retained verdict; it does not convert a FAIL to PASS.
A residue exit of 7 may mean discovered residue or an unchecked scope; read that lane's retained output.
