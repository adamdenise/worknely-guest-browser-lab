# Stage 02 — Cross-Platform Physical Accessibility Evidence Consolidation & Final Strict BFCache Remediation V1.0.0
Date 2026-12-11. Candidate V1.0.6-O06. Baseline a85c35e0f63222cf398b401432d419e254f53bea.
Disposition: owner accessibility intake and direct automated raw-log re-verification SUCCESS; physical strict acceptance PARTIAL/BLOCKED. Stage 03/release HOLD. Security and Remediation Locks retained.

## 1. New owner evidence
On 2026-12-11 owner reported successful Android validation after the 14-item TalkBack pilot procedure was presented. Record REPORTED_PASS only; no individual checklist selections, raw audio/video, device model, Android/Chrome/TalkBack versions, operator independence, exact served identity, per-language observations or UTC execution timestamps supplied. Do not claim 14/14 or six-language completion. Prior iOS VoiceOver and PHYS03/04/09/10 owner functional reports retained from commit 2a430632dd5dea0b5a827973059ed3a0d874f66c. Six of seven listed controls have positive owner reports, not a Stage 02 acceptance percentage. No personal data or raw media published.
Prior TalkBack NOT_RUN/BLOCKED for assistant access is superseded only in owner-reported functional scope; formal physical evidence remains PARTIAL. No new assistant physical execution.

## 2. Direct raw CI log re-verification performed this turn
Source run 48384164942 (2026-12-09), job IDs 148589959732 (Chromium), 148589960457 (native WebKitGTK), 148589960529 (Playwright WebKit). Fetched decoded logs via GitHub connector, removed timestamp prefixes, parsed standalone JSON reports (not script echo), independently counted cases status PASS_BFCACHE and actualBFCacheObserved=true. For every afterSamples record compared documentId with before.documentId, required exact ordered type/persisted sequence pageshow:false, pagehide:true, pageshow:true, and required fieldsEmpty, previewEmpty, scoreEmpty, pdfPreviewEmpty, pdfDownloadDisabled all true. Checked counts arrays for zero values. All six cases have three post-return samples each.
| Job | Mode | Destination | Strict case | Samples satisfying all checks |
|---|---|---|---|---|
| 148589959732 | prepared-pdf | not labeled in case | PASS | 3/3 |
| 148589959732 | pdf-preview | not labeled in case | PASS | 3/3 |
| 148589960457 | prepared-pdf | same-origin | PASS | 3/3 |
| 148589960457 | pdf-preview | same-origin | PASS | 3/3 |
| 148589960457 | prepared-pdf | separate-loopback-origin | PASS | 3/3 |
| 148589960457 | pdf-preview | separate-loopback-origin | PASS | 3/3 |
6/6 historical automated restores, 18/18 recorded snapshots consistent, 90/90 Boolean cleanup assertions true (five per sample); every counts array [0,0,0,0,0]. This is re-analysis of existing data, not new browser trials or unique cumulative coverage. Chromium and native candidate reports specify no-store. Native trustedReturn field recorded same candidate loopback URL and zero errors. JSON event objects contain type/persisted, not individual isTrusted flags; trust is historical harness scope, not independently established by this parser. No raw device attestation. One Chromium negative back-forward control separately reported PASS_BACK_FORWARD_CONTROL with different document and actualBFCacheObserved=false; never counted as strict.
Accessibility JSON reports: Chromium 25/25 O12 cases PASS; Playwright WebKit 25/25 O12 cases PASS; both physicalDevices=0 and screenReaderExecuted=false. Native WebKitGTK reports physicalDevices=0. Playwright WebKit strict engine gate NOT_RUN_NATIVE_SEPARATE_JOB, not an additional strict pass. No new CI runs, artifact downloads, remote origin admission or independent reviewer.
Source: https://github.com/adamdenise/worknely-guest-browser-lab/actions/runs/48384164942 ; job logs above. Prior architecture report 3ba804a8af75ed9c753a151063fc4752af38ec66 remains controlling. Prior 29/29 offline checks not rerun or added as new trials.

## 3. Remaining strict evidence and remediation decision
No new reproducible candidate confidentiality failure established by the current evidence. Automated strict coverage is supported directly, physical history cleanup reported positive, but physical strict restore not established. Do not change no-store, fabricate events, weaken profile guard, or relabel fresh history as restored. No candidate patch justified solely by absence of device access.
P03 contract at 5c714f04f0117e9e498fed5b0671c6f56371dce2 remains mandatory. Exact physical configuration and document-start observer must be admitted, compared with/without on D03/D01, reload negative and separate untrusted-event rejection; stop on observer impact, overflow or missing provenance. Only then obtain exact candidate PHYS09/10 with native trusted event provenance, same document and full timed cleanup. Android evidence cannot silently substitute for required iOS configuration. If native restore is unavailable, collect actual exclusion evidence where possible and record strict BLOCKED_NOT_OBSERVED, not PASS. No attached device or qualified observer accessible to assistant now.
Practical evidence intake: accept existing Android/iOS recordings if they exist; record device family/model, OS/browser/service versions, locale, actual spoken output and focus, operator, execution UTC, raw file digests and exact candidate identity; leave unknowns explicit. No repeat of owner functional checks merely to obtain another summary. Independent operator handles remaining evidence gaps under prior contract. No claim independent review completed.
Possible future contract revision (not approved or implemented): separate mandatory security behavior for both fresh navigation and true restore from per-engine eligibility; retain physical strict gate unless owner explicitly approves revised risk criteria after independent review. Historical strict OPEN remains unchanged. Residual A09–A12 retained. No release authorization.

## 4. Verdict
- Owner Android accessibility functional REPORTED_PASS, iOS REPORTED_PASS; both formal PARTIAL.
- Direct raw-log re-verification SUCCESS 6/6 restores, 18/18 snapshots, 50/50 automated accessibility.
- PHYS03/04 formal PARTIAL; PHYS09/10 physical strict OPEN; P03 BLOCKED.
- Independent external acceptance BLOCKED; Stage 02 PARTIAL; Stage 03 and production HOLD.
One documentation addition only to isolated lab main; no changes to application, workflows, previous evidence, header policy, deployment, live Supabase, public visibility or security gates. Zero new paid resources. Post-write compare required.
