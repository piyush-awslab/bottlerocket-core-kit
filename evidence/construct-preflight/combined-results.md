All attempts remain recorded. The first attempt was refused before provisioning because the lane repositories lacked documents referenced by the unchanged allowlist.

| Attempt | Lane | Result | Run exit | Evidence SHA256 |
| --- | --- | --- | --- | --- |
| 1 | pkg-20261214-1-32-smoke | REFUSED / NOT RUN | 6 | none |
| 1 | pkg-20261214-1-32-conformance | REFUSED / NOT RUN | 6 | none |
| 1 | pkg-20261214-1-33-smoke | REFUSED / NOT RUN | 6 | none |
| 1 | pkg-20261214-1-33-conformance | REFUSED / NOT RUN | 6 | none |
| 1 | pkg-20261214-1-34-smoke | REFUSED / NOT RUN | 6 | none |
| 1 | pkg-20261214-1-34-conformance | REFUSED / NOT RUN | 6 | none |
| 1 | pkg-20261214-1-35-smoke | REFUSED / NOT RUN | 6 | none |
| 1 | pkg-20261214-1-35-conformance | REFUSED / NOT RUN | 6 | none |
| 1 | pkg-20261214-1-36-smoke | REFUSED / NOT RUN | 6 | none |
| 1 | pkg-20261214-1-36-conformance | REFUSED / NOT RUN | 6 | none |
| 1 | pkg-20261214-1-37-smoke | REFUSED / NOT RUN | 6 | none |
| 1 | pkg-20261214-1-37-conformance | REFUSED / NOT RUN | 6 | none |
| 1 | pkg-20261214-signing | REFUSED / NOT RUN | 6 | none |
| 2 | pkg-20261214-1-32-smoke-r2 | PASS | 0 | 4f6c8271c070b7a0c276497e70225d0ef54340cfa0b6450bf126a3240b818932 |
| 2 | pkg-20261214-1-32-conformance-r2 | PASS | 0 | 9270fa881a2ea987feb8f12f5b93e4d39779e17b71814418fd7c96e40e797a6b |
| 2 | pkg-20261214-1-33-smoke-r2 | PASS | 0 | f8bd15dca224b13affdd9036e41d9cb58c833603ba12793e213e34822183248d |
| 2 | pkg-20261214-1-33-conformance-r2 | PASS | 0 | 827da33f1f1dd9025ddb7735d54c0a675441f7ab7dbf33dff30a861ec870dbd7 |
| 2 | pkg-20261214-1-34-smoke-r2 | PASS | 0 | 38e9f0136bcdf17776b7dd5a63f36f62487b1f33f95fa484b6401b9e02dcf187 |
| 2 | pkg-20261214-1-34-conformance-r2 | PASS | 0 | fbb89d6208187e4867318369f8972e2d31e797a9780757f192b4330f3e5e1132 |
| 2 | pkg-20261214-1-35-smoke-r2 | PASS | 0 | e18e5e916491e548d59bfd640ea4d16940e43ef996b231e97d711b77306afc60 |
| 2 | pkg-20261214-1-35-conformance-r2 | PASS | 0 | 98b13356bd3a441b3d2465d449656db15e5e85ea27549d3a1d000c4bf4a177ca |
| 2 | pkg-20261214-1-36-smoke-r2 | PASS | 0 | 341e380deef204f4dc8a5ab8132f0383beb81a7f604242950ede79fe47e773f1 |
| 2 | pkg-20261214-1-36-conformance-r2 | PASS | 0 | d33b7033abf8562ea27358e8c1b2146ab0249b7febee9acbba644c1b43fa8251 |
| 2 | pkg-20261214-1-37-smoke-r2 | PASS | 0 | fa1c48a491903821daca2548411f5e79a50c633488bbffb2670e3de0c6972fb3 |
| 2 | pkg-20261214-1-37-conformance-r2 | PASS | 0 | 31994d25222c63c5ea96a7965b34692741115185d68a99a470d8dded21a92a5b |
| 2 | pkg-20261214-signing-r2 | PASS | 0 | 06775c18ae88db9077e232ef1ec1ae5cfe65b998305b3b0e2ad7da1090d1b7cf |

An exit-6 refusal without runtime evidence is NOT RUN, not a package-test failure or pass.

The parent owns AMI and snapshot cleanup. This report does not authorize image cleanup.
Runtime scope is x86_64. Kube-proxy has package-build evidence only; signing covers local RSA-SHA256 and does not claim a Roles Anywhere credential exchange.
Four host binary hashes are measured on primary n1. Independent AWS DescribeInstances and matching Ready node providerIDs verify the exact AMI and x86_64 architecture on all three nodes in each conformance lane; peer binaries are not independently hashed.

Conformance focuses on `[Conformance]`, excludes `[Serial]`, `[Disruptive]`, `[Slow]`, and `Garbage.collector`, runs in parallel, and allows `--flake-attempts=3`. Results are filtered conformance, not full certification. Construct retains pod log observations and final Pod JSON; it does not export the JUnit files from the pod's `/tmp/results` volume. Separate read-only full stdout captures, with Pod UID and digest receipts, are recorded under each completed lane's `supplemental_full_log`.

| Latest conformance lane | Passed | Failed | Flaked | Pending | Skipped |
| --- | --- | --- | --- | --- | --- |
| pkg-20261214-1-32-conformance-r2 | 372 | 0 | not reported | 0 | 6252 |
| pkg-20261214-1-33-conformance-r2 | 380 | 0 | not reported | 0 | 6361 |
| pkg-20261214-1-34-conformance-r2 | 385 | 0 | not reported | 0 | 6759 |
| pkg-20261214-1-35-conformance-r2 | 399 | 0 | not reported | 0 | 6956 |
| pkg-20261214-1-36-conformance-r2 | 404 | 0 | not reported | 0 | 7175 |
| pkg-20261214-1-37-conformance-r2 | 423 | 0 | not reported | 0 | 2783 |

Supplemental warm-cluster cleanup readback (original Construct audit exits remain unchanged):

| Cluster | Supplemental residue exit | Test Node absent | Test namespace absent | Temporary access removed |
| --- | --- | --- | --- | --- |
| construct-warm-1-32 | 0 | True | True | True |
| construct-warm-1-33 | 0 | True | True | True |
| construct-warm-1-34 | 0 | True | True | True |
| construct-warm-1-35 | 0 | True | True | True |

Final read-only cleanup verification passed: 25 instance deletions recorded, 0 active test instances, no remaining tagged volumes, network interfaces, security groups or VPCs, and 6 disposable EKS stacks deleted with their access entries and IAM cluster roles. The four temporary warm-cluster caller entries are absent; all six warm clusters remain.
Receipt: `/home/fedora/Repositories/runs/package-updates-20261214/evidence/construct-preflight/attempt-2/final-cleanup-readback/summary.json` (SHA256 `93fe6f917428dfccc10cb5bcbd88adf92b85d9e1ec8e2b4e43db40f535d0cb01`).
