# RD01 final resource evidence

Candidate: V3.2, reconstruction source 7d7cc46f4c172cd6ac120cba4d70527bfeffe29f. Export run 49393644754, artifact 16810385579.

## Accepted scope
Cross-engine repeatability run 49386093599: nine passing runs, three per engine, without old-space flag. Chromium constrained run 49394204839, job 152026261216: three passing runs with old_space_flag=true, 180 matrix, 360 persistent, 9 UI and 3 deadline checks. Heap deltas MiB: -1.789, +1.589, -4.809 (limit 8). Backing storage deltas: -2.493, -1.020, -2.073 (limit 8). RSS/PSS all within 32 MiB screening limits. Evidence artifact 16810732205, SHA256 df1cf0d76d885bc813d60e9d70a398045f86832ddf03a8b7fbd2f347eb5fe425 (provider metadata).

## Residual gate
CI resource screening: PASS. Historical local heap excursion +12.82 MiB remains unexplained. CI does not establish local reproduction or object-level attribution. Do not waive the local criterion without explicit acceptance-contract review. No confirmed defect justifies candidate changes. Residual gate OPEN; RD01 PARTIAL. No promotion or deployment. Security Lock retained.

## Acceptance contract amendment — 2026-12-14
Decision: CI resource acceptance is SUCCESS within the tested scope. The historical local +12.82 MiB excursion remains recorded as an unresolved historical failure; its cause is unknown. CI/local infrastructure equivalence is NOT demonstrated. For operational resource screening, the owner-requested contract revision substitutes the reproducible pinned CI protocol for the unavailable historical local environment; this is a change of acceptance scope, not a claim of equivalence or a retrospective PASS.

All original numerical thresholds remain unchanged (heap/backing storage 8 MiB, RSS/PSS 32 MiB). Require exact candidate pins, three uninstrumented Chromium runs with old_space_flag=true, and existing cross-engine evidence. Diagnostic snapshots are not independent acceptance evidence. Reopen the residual investigation upon any threshold failure, candidate or protocol change, reproducible retention growth, or new evidence of the historical defect. Historical local reproduction and complete dominator attribution remain OPEN as residual investigations. No candidate changes, promotion, deployment or security lock release authorized by this amendment. Operational CI resource gate PASS; broader RD01 closure remains subject to other mandatory gates and independent review. This amendment is not an independent audit.
