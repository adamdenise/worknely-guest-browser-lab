# Stage 02 — Zero-Budget Android TalkBack & Strict BFCache Evidence Remediation V1.0.0
Date: 2026-12-11. Candidate V1.0.6-O06.
Baseline main: 2a430632dd5dea0b5a827973059ed3a0d874f66c.
Scope: zero-cost feasibility, historical replay and offline rejection checks, bounded execution packet. No new physical device session or independent human review. Stage 02 PARTIAL; Stage 03/release HOLD; Security Lock and Remediation Lock retained.

## 1. Immutable references and newly checked access
- Prior consolidation at baseline; P03 contract at 5c714f04f0117e9e498fed5b0671c6f56371dce2. Existing acceptance conditions are unchanged.
- Candidate artifact 16326547773; historical inner ZIP SHA-256 745ce252867d3ebd771a2cb465274a45869c119883169819434381c30f7dae55; no fresh artifact hash or live device admission performed.
- GitHub compare confirmed baseline identical to main before work. Connector discovery returned no matching physical device provider. No authenticated Firebase/BrowserStack physical session, independent operator, attached Android or Mac accessible in this turn.

## 2. Zero-cost feasibility — official docs reviewed 2026-12-11
| Method | Finding | Admission |
|---|---|---|
| Android Device Streaming, Firebase Spark | 30 no-cost minutes/project/month; remote physical devices; Android Studio + authorized project access | preferred conditional path; exact browser, TalkBack version, audio capture, free quota and operator access unverified |
| Firebase Test Lab Spark | 5 physical test runs/day; application APK/Robo or instrumentation context | supplementary only; does not establish exact website or native spoken TalkBack coverage |
| BrowserStack Live | real Android web screen-reader feature; BSTalkback is provider variant based on TalkBack; account and device entitlement needed | free exact entitlement and equivalence unproven; no purchase/trial signup |
| Borrowed actual Android with independent operator | zero direct cost if available | preferred alternative; not assigned |
| GitHub runner/emulator | automated only | cannot close physical TalkBack or iOS gates |
| Android CDP | Page.addScriptToEvaluateOnNewDocument and diagnostic backForwardCacheNotUsed API; remote debugging of Chrome | prospective observer only, calibration mandatory; Android results cannot replace Firefox iOS/Safari evidence |
| Apple Web Inspector | connected Mac, inspectable content required | blocked by absent access; Firefox inspectability not established |
Sources: https://firebase.google.com/docs/test-lab/usage-quotas-pricing ; https://developer.android.com/studio/run/android-device-streaming ; https://firebase.google.com/docs/test-lab/android/get-started ; https://www.browserstack.com/docs/live/accessibility-testing/screenreader-android ; https://chromedevtools.github.io/devtools-protocol/tot/Page/ ; https://developer.apple.com/documentation/safari-developer-tools/inspecting-ios .
No account creation, paid resource, third-party access grant or disclosure performed. No claim that 30 minutes can complete six-language matrix or that cloud audio is available.

## 3. Executed historical replay (new execution, old evidence)
Read exact blobs at immutable commits; classification performed with locally authored offline JS, not native events.
| Evidence | Commit | Blob | Result |
|---|---|---|---|
| D01 trials 1,2 | b30f32a27c48fa52264c20c00e303b16125cd2d1 | 0494b504500f0912f53cd2221f9f26795fe41840 | FRESH_HISTORY x2 |
| D03 trial 1,2 | 13105f586d9794f16c22b4744814523685e50c36 | 8b74b904de75cb01f077b495c4aac81101163776 | INCONCLUSIVE; STRICT_RESTORE |
| Reload negative | 93bcb4afb5a9a0f9e52016d4a8e01a51c65bf78a | 136f7c7e1be63610edc7ffa1e18dda6f839e61da | RELOAD |
5/5 matched expected. D03 positive concerns synthetic diagnostic with different cache policy, not candidate. D01 two fresh loads preserved; no inference of sole cache-policy causality. Transcribed owner evidence not independently attested.

## 4. Executed offline negative tests
Used D03 trial 2 as seed and cloned separately for each mutation. All expected/actual INCONCLUSIVE (24/24):
missing return; empty document; different document; marker lost; overflow return; overflow missing; baseline overflow; baseline marker false; untrusted initial; untrusted hide; untrusted return; missing hide; return persisted false; hide persisted false; initial persisted true; wrong document event; duplicate seq; reordered events; navigation mismatch; unknown navigation; baseline prefix mismatch; extra event; string persisted; missing baseline events.
Total 29/29 offline checks, not 29 new physical trials. Replayed subset overlaps prior P03 evidence; do not sum as unique physical tests.
Reproduction classifier (diagnostic marker only, not candidate acceptance oracle):
```js
function classify(t){
 const a=t?.baseline,b=t?.returned;
 const match=(es,k,p)=>Array.isArray(es)&&es.length===k.length&&es.every((e,i)=>e.kind===k[i]&&e.persisted===p[i]&&e.trusted===true&&e.sameDocument===true&&Number.isInteger(e.seq)&&e.seq>0&&(i===0||e.seq>es[i-1].seq));
 if(!a||!b||typeof a.documentId!=="string"||!a.documentId||typeof b.documentId!=="string"||!b.documentId||a.marker!==true||a.overflow!==false||b.overflow!==false||!match(a.events,["pageshow"],[false]))return "INCONCLUSIVE";
 if(a.documentId===b.documentId&&b.marker===true&&["navigate","back_forward","reload"].includes(a.navigationType)&&a.navigationType===b.navigationType&&match(b.events,["pageshow","pagehide","pageshow"],[false,true,true])&&a.events[0].seq===b.events[0].seq)return "STRICT_RESTORE";
 if(a.documentId!==b.documentId&&b.marker===false&&match(b.events,["pageshow"],[false])){if(b.navigationType==="back_forward")return "FRESH_HISTORY";if(b.navigationType==="reload")return "RELOAD"}
 return "INCONCLUSIVE";
}
```
Limitations: classifier assumes structurally well-formed event objects; not a hostile-input schema validator or cryptographic proof. External observer and calibration not executed. Exact origin, timing, raw evidence and cleared candidate fields must be assessed separately.

## 5. Bounded execution packet — not executed
A. Before any remote session: independent operator assigned; explicit provider access approval; isolated Spark project/no billing upgrade, confirm remaining quota and exact physical device/browser; prove actual Android TalkBack availability, audible output and evidence capture; synthetic CV only. Stop if unavailable. Proposed allocation of 30 minutes: admission 5, pilot 15, evidence export/erase 10; estimates only, not proof of full matrix. If pilot succeeds schedule remaining languages within available free quotas; do not reduce scope to fit.
B. TalkBack: record device model, OS/browser/service versions, locale, physical provenance, UTC, operator, candidate served identity. For each required locale EN/RO/IT/DE/FR/ES record actual spoken labels/roles, focus order, invalid focus, ATS/result and PDF status changes, disabled actions, cleanup, enlargement/rotation/touch per prior handoff. Preserve failures, raw evidence hashes and attributable observations. No desktop or vendor surrogate assumed equivalent. Erase remote device at end.
C. BFCache: on exact admitted physical configuration attach qualified observer before lifecycle; no page/response rewriting, network routing, storage writes, forced cache flags, fake events or no-store changes. Compare D03/D01 with and without observer; include reload negative and separate untrusted-event rejection. Confirm same bounded eligibility and provenance, stop on discrepancy or overflow. Then PHYS09/10 only if observer admitted: ordered trusted pageshow false/pagehide true/pageshow true, same ephemeral document, exact origin, complete cleared postconditions at actual first observable and delayed samples. Fresh history return does not pass strict gate. Keep diagnostic and candidate identity separate. Android pilot cannot close iOS.
D. Independent external review: a human not owner/implementer/internal assistant verifies provenance and residual gates, produces attributable verdict. No automatic release.

## 6. Disposition
Feasibility review SUCCESS; offline checks SUCCESS 29/29; physical TalkBack BLOCKED/NOT_RUN; P03 BLOCKED; PHYS09/10 strict OPEN; PHYS03/04 and VoiceOver formal PARTIAL (owner reports retained); independent review BLOCKED. Stage 02 PARTIAL. Stage 03 and production HOLD.
One new documentation file only, on main; no candidate, workflow, existing evidence, header policy, deployment, live Supabase, or production changes. No new physical execution claimed. Post-commit diff verification required.
