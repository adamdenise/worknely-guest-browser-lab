# Stage 02 — Physical HTTPS BFCache Root Cause & Candidate Security Architecture Review V1.0.0

Date: 2026-12-10. Candidate: V1.0.6-O06. Baseline repository HEAD: 177d0f6fc9ea28e4979adf101cbc6f8ef199421f.
Scope: read-only local examination of exact candidate application lifecycle source, existing evidence and limited new local coordinator probes; document-only repository addition. Not an independent external audit, physical candidate test, deployment, or release approval.

## 1. Evidence and provenance

- Physical synthetic observations: D03 13105f586d9794f16c22b4744814523685e50c36; D01 b30f32a27c48fa52264c20c00e303b16125cd2d1; D02 a75e463644625f6bd369ffbc26a06f2b7cc11136; D04 97f9ff822c027f963cbea63aa3f7ab874a1a0eb4; negative reload 93bcb4afb5a9a0f9e52016d4a8e01a51c65bf78a; repeatability 177d0f6fc9ea28e4979adf101cbc6f8ef199421f (blob f717ab1264bcc6b5007912c845b52b46807e9b84).
- HTTPS admission: a5d3cbd19d604af038b98900f561a6a703c6191e (blob 044383c25401a09b76761791c136adf0cc74457e), diagnostic 8/8, candidate 13 assets and required canonical redirect. Historical, not a new live admission.
- Exact candidate cross-engine evidence: 01692f1bcf1423abb8917ff2b7b114ffd2479948, run 48384164942; workflow 8fc9fa1fb0a302b8274410c3e101e9967e68b8a1 (blob 7921eadb803da734292fc2b924718fb99f4a7f02). Six real strict candidate restorations (Chromium prepared/preview two; native WebKitGTK same-origin and separate-loopback-origin four); one disabled-cache history control. 79 historical tests include these, calibrations, exports, accessibility and emulated timing. All on automated loopback, not physical HTTPS.
- Direct automated matrix: 54a02c741716b3d741b5c3f820055dd415ed41b1 (blob 646bd2452b4f2a1c5b8e3a5b791dfa5344db169a), run 48404786338, 138/138, no skipped. Its O06 tests observed history reload, not strict BFCache; do not merge counts or relabel.
- Native synthetic calibration: ecb49d7d473ba832adb6e73795d8e1d68079a310, run 48421649272, 16/16 strict (8 no-store, 8 cacheable), 4/4 calibrations, 2/2 negative reload. Previous failed run 48420508845 preserved; harness changed driver, navigation and runtime together, so no single-factor causal attribution.
- Downloaded historical GitHub Actions artifact 16326547773 (handoff run 48386038345). Inner ZIP Worknely_V106_O06_Physical_Lab_Site.zip SHA-256 745ce252867d3ebd771a2cb465274a45869c119883169819434381c30f7dae55. Local verification: all 14 file hashes match manifest; 11 candidate pins match the historical cross-engine and direct matrix records; exact inventory; eight HTML SRI declarations independently match bytes. No file modifications. Live direct fetch from local environment failed DNS resolution; no claim of fresh deployment verification. No fonts or candidate archive republished.
- Locally recalculated SHA-256 for 32 screenshot attachments used across six physical reports and visually compared the reported values; matches observed. These hashes identify files, not authenticated browser telemetry. No screenshots published.

## 2. Root cause disposition

| Cell | HTTP policy | Instrumentation | Strict restores | New documents | Inconclusive |
|---|---|---|---:|---:|---:|
| D01 | no-store | minimal | 0 | 2 | 0 |
| D02 | no-store | extended | 0 | 2 | 0 |
| D03 | private, max-age=60 | minimal | 2 | 0 | 1 |
| D04 | private, max-age=60 | extended | 2 | 0 | 0 |

Eight conclusive history trials, four strict restores, four new documents; separate negative reload 7/7. In each positive: same document ID, marker true, trusted initial nonpersisted pageshow then persisted pagehide and persisted pageshow, no overflow. In each negative history return: changed ID, marker false, trusted nonpersisted pageshow, navigationType back_forward. Negative explicit reload has navigationType reload. Prior D03 origin/route rejection stays inconclusive; full URL unavailable, no inference of cause. D01/D02 second trials are sequential newly created documents, not independent browser sessions.

RC01 — CONFIRMED OBSERVATION: policy-associated difference across both instrumentation modes in one owner-operated iPhone session; four-cell coverage and targeted positive repeatability succeeded. RC02 — LEADING HYPOTHESIS: main document no-store contributed to exclusion in this environment. No direct engine exclusion reason, verified exact browser/version/OS, controlled randomized independent sessions, or device-side header capture. RC03 — NOT SUPPORTED: instrumentation alone explains the difference; D04 retained counters and lifecycle. RC04 — NOT ESTABLISHED: universal no-store exclusion, causal mechanism in Safari, candidate behavior on physical device. Automated native synthetic and exact-candidate no-store restores are counterexamples to a universal exclusion rule. RC05 — NO PRODUCT DEFECT ESTABLISHED BY FIXTURE: synthetic marker retention/reset is not candidate confidentiality evidence.

External technical background (consulted 2026-12-10, not candidate evidence): https://web.dev/articles/bfcache and https://developer.chrome.com/docs/web-platform/bfcache-ccns ; historical WebKit issue https://bugs.webkit.org/show_bug.cgi?id=202314 illustrates engine-specific changes, not a determination of this device's behavior. HTTP response storage and in-memory history restoration are different mechanisms; no-store is not a universal BFCache prohibition. Do not equate history back, navigationType, or pagehide persisted alone with a restore.

## 3. Exact candidate static security review

| ID | Source (artifact file:line) | Finding / disposition |
|---|---|---|
| A01 | _headers:1–9 | Global no-store, CSP, frame denial, no-referrer, restricted permissions, same-origin CORP, noindex. RETAIN. HTTP caching is not a memory-lifecycle guarantee. |
| A02 | index.html:1–2 | External pinned scripts and stylesheet; form controls initially disabled, autocomplete off for input/textarea. 8/8 SRI verified. Browser autofill/history behavior still needs physical evidence. |
| A03 | app.js:14–18, 30–36 | Clear resets seven CV fields plus resume/job, CV preview, result reference, rendered ATS output and invalid flags; registered at pagehide and every pageshow. Source control exists; exact physical cleanup remains OPEN. |
| A04 | pdf-ui.js:19–24, 28–29 | Clear increments UI sequence, drops request snapshot, clears preview, invalidates coordinator, cancels expiry and revokes object URL/timer. Invoked at pagehide, persisted pageshow and hidden visibility. |
| A05 | coordinator.js:23–48 | Revision fencing, AbortController, immediate logical cancellation, active job retained until actual settlement; current() after render and inspect protects stale publication. |
| A06 | coordinator.js:27, 44, 51; pdf-ui.js:26–27 | Ready bytes expire (120s default), take is one-shot and explicit, UI requires trusted activation and unchanged snapshot; URL revoked on cleanup or after 30s. Previously handed-off OS files cannot be revoked. |
| A07 | native-renderer.js:521–551 | Build-embedded pinned public font bytes, length and SHA-256 verified, no runtime font fetch in loader, abort checks around render. Synchronous render cannot be forcibly interrupted; logical fencing is essential. PDF byte inspection is scoped to pinned producer, not general PDF security certification. |
| A08 | profile-guard.js:4–17 | Initial asynchronous profile admission checks SW/controller, CacheStorage, IndexedDB, local/session storage and cookie visibility; fail-closed timeout/unsupported API; preserves preexisting data. Controller change locks UI and calls pagehide cleanup. Trust requires separate known origin; hostile SW can substitute app. |
| A09 | app.js:33; pdf-ui.js:29 | Hidden visibility clears PDF only, not CV/ATS. Do not infer app-switch confidentiality, OS snapshots or background termination safety from history tests. Establish separate threat model/requirement before changing behavior. |
| A10 | profile-guard.js:12–17 | No full profile re-admission at restored pageshow; external same-origin storage changes during suspension may not be caught by controllerchange. Residual cross-context risk to investigate with authorized clean synthetic profiles; not an observed exploit. |
| A11 | coordinator.js:26,40–51; pdf-ui.js:24–27 | Clearing references and logical invalidation are not guaranteed byte zeroization or OS clipboard/download removal. Do not claim physical heap erasure. |
| A12 | app.js:33–36; index.html:1 | Mount is async after profile admission, fields clear on mount and pageshow. Need earliest visible state, delayed browser form restoration, focus/autofill, and post-return sampling; existing automated snapshots at 0/250/1000 ms do not prove absence of a pre-paint transient. |

No new confirmed product defect from these observations. A09–A12 are residual review items, not silently waived. This review is of lifecycle-relevant application source, not a line-by-line audit of the full jsPDF dependency, all ATS code or production site.

## 4. New limited local coordinator checks

Node v22.16.0, exact extracted coordinator.js SHA-256 88da8c55830f46dacec56ee13e7d57e3531f4ee6c18b14ae91beb75e8ccb1fac, real createCoordinator and injected deterministic render/inspect stubs with synthetic normalized request (Alex Example; all other fields empty, ATS/a4/en; 120-byte stub prefix %PDF-). 13/13 assertions executed:
1. Pending busy.
2. Abort signal.
3. Logical cancellation drops readiness.
4. Cancel response CANCELLED.
5. No overlap before actual settlement (BUSY).
6. Late render cannot publish after clear and settlement.
7. Cancel during asynchronous inspect drops readiness.
8. Late inspection cannot publish.
9. Ready only after successful stub inspection.
10. Explicit take required.
11. Expiration denies take (injected clock, TTL 100).
12. Take one-shot.
13. Clear denies take.

Method: defer render/inspect via Promise, call clear, resolve deferred operation, await event-loop settlement; separate ready coordinator with fake clock; assertions on state and result. These are coordinator-only local probes with stub PDF data, not a renderer/browser/physical run or an independent review; do not add to historical 138 as unique regression coverage. No repository code modified.

## 5. Architecture decision

Retain unchanged exact V1.0.6-O06 and no-store, separate synthetic diagnostic origin, all pins and Security/Remediation Locks. Do not enable private/max-age on sensitive candidate to force a restoration; do not disable BFCache artificially or use unload listeners, fake PageTransitionEvents, persisted local/session storage markers, or test-only modifications to qualify exact candidate. Keep browser-controlled eligibility separate from confidentiality postcondition.

Two legitimate observed paths: (a) new document, trusted nonpersisted pageshow and distinct ID, secure initialization/cleanup; (b) actual BFCache restore, same ID and trusted persisted hide/show, with full cleanup. Both must protect CV/ATS/PDF, including late asynchronous operations and disabled download. A fresh history return can pass behavioral privacy tests but cannot pass an original strict restoration requirement. No automatic exception, N/A or acceptance-gate rewrite.

## 6. Proposed next-stage protocol (not executed)

Stage 02 — Exact Candidate Physical HTTPS Lifecycle & BFCache Evidence Acquisition V1.0.0.
- P01 identify actual app/browser name, version and iOS version, device family only; avoid personal identifiers. Do not infer Safari from lab title or iPhone chrome.
- P02 re-admit exact HTTPS candidate origin https://worknely-stage02-safari-lab-7f42.pages.dev: 13 assets plus canonical alias, hashes and security headers, no deployment. Verify isolated profile; use synthetic data only.
- P03 calibrate external, no-persistence instrumentation in same physical browser/session, both positive and negative. Use external device/browser instrumentation capable of injecting before page lifecycle, recording trusted events and document identity without altering served bytes, changing cache policy or suppressing BFCache. Validate on D03 and D01; if tooling alters eligibility, stop and mark blocked. Owner-operated in-page diagnostic is not independent. No requirement to purchase equipment.
- P04 exact candidate prepared-PDF case (PHYS09): establish populated fields, ATS/CV, prepared PDF and enabled download; navigate to admitted neutral /away same tab, native Back; capture pre/post identity, ordered native events, immediately-visible and subsequent state. Repeat within bounded protocol if available.
- P05 exact candidate preview case (PHYS10): prove populated content preview, then same history sequence. Confirm fields, CV, ATS and PDF preview empty, download disabled, no unexpected persistence/network, no stale async revival at return and subsequent checkpoints. Use existing candidate instrumentation externally; no real user data.
- P06 test fresh history path and explicit reload separately; test in-flight render/inspect cancellation, stale completion and object URL revocation in bounded controlled environment. An actual restore is mandatory for each strict PHYS09/10 gate; if device does not offer restore under no-store, record behavioral PASS if observed and strict gate BLOCKED_NOT_OBSERVED. Do not repeatedly force eligibility.
- P07 independent external reviewer verifies evidence and limitations; physical accessibility (VoiceOver/TalkBack, Android) retains separate gates. Prior VoiceOver device freeze requires safe alternative tester; no repeat on same device if unsafe.
- P08 If a reproducible security postcondition failure is found, design minimal isolated candidate derivative, preserve baseline, repin all modified assets/SRI, rerun original matrix and physical evidence. A cache-policy experiment is separate synthetic diagnostic only. If browser cannot restore exact candidate, gather direct exclusion evidence or use another eligible physical browser/device and keep original obligations visible. Any revised acceptance policy requires explicit owner approval, documented risk analysis and independent review; it cannot retrospectively turn FAIL into PASS.

## 7. Verdict

Architecture review execution: SUCCESS (defined scoped static/evidence review completed).
Integrity: SUCCESS 14/14 file hashes, 11/11 candidate pins, 8/8 SRI. New coordinator local checks SUCCESS 13/13.
Root cause attribution: PARTIAL (leading policy-associated hypothesis, not verified browser-specific mechanism).
Four-cell synthetic coverage and positive repeatability: SUCCESS; D01/D02 strict restoration FAIL 0/2 each preserved.
Exact physical candidate BFCache, PHYS09/10: OPEN. Physical accessibility, browser identity and independent external review: OPEN. Stage 02 PARTIAL. Stage 03 HOLD. Production release HOLD. Security Lock and Remediation Lock retained. No paid resources, live Supabase, production deployment or candidate changes.

Repository write is restricted to this new report. A post-write compare is required to verify only this path was added.
