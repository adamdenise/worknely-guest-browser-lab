# Stage 02 — A09–A12 Real Browser Regression & Cross-Engine Security Validation V1.0.0
Date 2026-12-11. Candidate V1.0.6-O06-A09-A12-V1.0.0 experimental; original baseline main 298ef7da835752a6ca3213f9170039228677e316. No deployment, merge, production authorization or adoption of proposed acceptance contract. Stage 02 PARTIAL; Stage 03/release HOLD; Security and Remediation Locks retained.

## 1. Executed historical matrix and cross-engine regression
Workflow commit ba635fc5c3b94ada9678e9e9c304ceff83729d78, run 48820034340. Reused immutable workflow sources 70ef24830066b2c39df525a12463a3129b185ba5 (blob d232bcf11cb577db7891284df7bd0c577bfc221f) and 8fc9fa1fb0a302b8274410c3e101e9967e68b8a1 (blob 7921eadb803da734292fc2b924718fb99f4a7f02). Added exact handoff admission, verified original 11 pins before applying generator, verified all 14 extracted file hashes, 5 changed assets and 8 recalculated SRI, original headers unchanged. Adapted candidate identity/hash assertions, not historical test success criteria. Used artifact 16326547773 and pinned generator from f1e0d954d6d2136489b9f6638c5aea806c9c95f4. Token scoped read-only to actions/contents, no persisted checkout credentials.
| Job ID | Scope | Result |
|---|---|---|
| 150106070181 | Playwright 1.62 Chromium 54 historical + 15 extended | 69/69 PASS |
| 150106070317 | Playwright 1.62 WebKit 54 historical + 15 extended | 69/69 PASS |
| 150106070331 | Chromium cross-engine | 2 calibrations, 3 lifecycle, 6 PDF exports, 25 accessibility, 3 viewport timings PASS |
| 150106070388 | WebKit cross-engine | 6 PDF exports, 25 accessibility, 3 viewport timings PASS; strict WebKitGTK separate |
| 150106069561 | native WebKitGTK | 2 calibrations, 4 strict lifecycle cases PASS |
Total 217/217 executed checks in this run (138 matrix + 79 cross-engine); these are reported checks, not necessarily 217 unique security controls. All five jobs completed success. Parsed standalone JSON from raw logs; 11/11 parsed candidate-pin reports each match the 11 exact derivative pins. Six true automated restores, 18/18 recorded post-return snapshots with same document, ordered pageshow false/pagehide true/pageshow true, five cleared Boolean fields and all-zero storage counts. No physical devices; loopback HTTP secure context only. Event trust per historical harness; no new independent attestation. 6 mobile timings are emulated viewport only. These observations do not imply absence of OS/heap exposure.
Run: https://github.com/adamdenise/worknely-guest-browser-lab/actions/runs/48820034340

## 2. First targeted run (failure preserved)
Workflow commit 2d1f3a02af66c60c2dfe683719ce7583249eae7f, run 48820601353. Both jobs completed failure. Parsed logs:
| Case | Chromium 150108059150 | WebKit 150108060160 |
|---|---|---|
| A09-PREPARED | FAIL harness CSP eval | FAIL harness CSP eval |
| A09-PREVIEW | FAIL harness CSP eval | FAIL harness CSP eval |
| A10-LOCAL | FAIL harness CSP eval | FAIL harness CSP eval |
| A10-CACHE | FAIL harness CSP eval | FAIL harness CSP eval |
| A10-IDB | FAIL harness CSP eval | FAIL harness CSP eval |
| A11-NATIVE-URL | FAIL harness CSP eval | FAIL harness CSP eval |
| A12-PREPARED | PASS (fresh history, not strict restore) | FAIL AssertionError, cause not established |
| A12-PREVIEW | PASS (fresh history, not strict restore) | PASS |
3/16 PASS, 13/16 non-pass (12 explicit tool/CSP errors; one undiagnosed assertion). Tool failures do not establish product defects or product passes. No CSP change or bypass.
Run: https://github.com/adamdenise/worknely-guest-browser-lab/actions/runs/48820601353

## 3. Corrected harness
Commit ecf8db9b7a3eeab4114c5fc7c1fb78ad3abb6cbb: replace 7 wait_for_function calls with bounded host-side polling using browser evaluate of a function (no in-page eval call), retain original predicates and deadlines, add assertion context and traceback. No application changes, no synthetic lifecycle event, no CSP override, no cache policy change. Corrected run 48820984975 started; at this record's cutoff both jobs in progress (IDs 150109420794 WebKit and 150109421619 Chromium). Do not count results until parsed. First run stays historical FAIL. New workflow is a separate attempt.
Run: https://github.com/adamdenise/worknely-guest-browser-lab/actions/runs/48820984975

## 4. Decision
Historical/cross-engine regression SUCCESS within executed automated scope. Targeted real browser acceptance PARTIAL pending corrected results. A09/A10/A12 physical and formal acceptance remain OPEN/PARTIAL; A11 logical and native browser evidence not OS or heap erasure. PHYS09/10, P03, independent review and physical accessibility evidence remain unchanged. No claim that privacy-first background clearing is approved UX. No production authorization. No additional application modifications. Isolated branch only; existing main verified identical before evidence write. Post-write compare required. No paid third-party resources.
