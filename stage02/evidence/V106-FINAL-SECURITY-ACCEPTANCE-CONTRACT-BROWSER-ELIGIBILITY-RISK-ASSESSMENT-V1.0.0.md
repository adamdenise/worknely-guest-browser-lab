# Stage 02 — Final Security Acceptance Contract & Browser Eligibility Risk Assessment V1.0.0
Date 2026-12-11. Candidate V1.0.6-O06. Baseline a7564287d46935a5d587c9819470bdda61f3bc8b (main identical before write).
Status PROPOSED / NOT EFFECTIVE. Authorization covers assessment and drafting, not waiver, adoption, or release. Existing acceptance contract, Security Lock and Remediation Lock remain binding. Stage 02 PARTIAL; Stage 03/production HOLD.

## 1. Evidence and technical basis
Read prior cross-platform consolidation at baseline and architecture review at 3ba804a8af75ed9c753a151063fc4752af38ec66; P03 contract 5c714f04f0117e9e498fed5b0671c6f56371dce2 remains controlling. Existing candidate artifact 16326547773 and inner ZIP SHA-256 745ce252867d3ebd771a2cb465274a45869c119883169819434381c30f7dae55; no fresh artifact admission or physical execution. Historical run 48384164942: 6 automated strict restorations, 18 consistent samples, 50 automated accessibility cases. Physical iOS/Android and cleanup have owner-reported positive behavior, not full formal proof. Diagnostic D01/D02 historical 0/2 strict each; D03/D04 2 strict each; one D03 inconclusive retained. Different cache policy and diagnostic identity prevent substitution for candidate.
Official sources consulted 2026-12-11: https://developer.chrome.com/docs/web-platform/bfcache-ccns ; https://web.dev/articles/bfcache ; https://developer.mozilla.org/en-US/docs/Web/API/Window/pageshow_event ; https://developer.chrome.com/docs/web-platform/bfcache-notrestoredreasons/ . HTTP cache storage and in-memory history restoration differ. Chrome allows some no-store pages to restore; eligibility varies with browser, configuration and eviction. Persisted pagehide is not proof of actual restore. Browser exclusion reasons may be unavailable or masked; absence is not proof of exclusion. No browser-specific root cause established from documentation alone.

## 2. Proposed security contract (SAC01–15)
All rows are proposed gates, not new passed tests. Both fresh history and actual restore require the security postcondition; explicit reload is a separate negative control.
| ID | Requirement and minimum evidence | Current scope |
|---|---|---|
| SAC01 | Exact candidate digest, pins, SRI, served origin/headers, isolated profile and device versions; independent admission | historical integrity only; current physical OPEN |
| SAC02 | Nine fields empty at first observable state and delayed 250ms/1s/10s samples; timestamps and earliest visible state | owner report + automated subset; physical PARTIAL |
| SAC03 | CV preview and references cleared | same |
| SAC04 | ATS output and result reference cleared | same |
| SAC05 | PDF preview cleared and old request invalidated | same |
| SAC06 | Download and cancel disabled; no stale activation | formal physical PARTIAL |
| SAC07 | Pending render/inspect invalidated; no stale publication after settlement; no overlap while busy | automated/internal support; physical scope OPEN |
| SAC08 | Object URL revoked, expiry and one-shot take enforced; no promise of revoking exported OS files | automated/internal support; remaining evidence OPEN |
| SAC09 | No unauthorized storage/network or revived autofill; profile re-admission risk examined | OPEN residual A10/A12 |
| SAC10 | Actual restore: same document and ordered trusted native pageshow false/pagehide true/pageshow true, qualified observer and cleanup; both modes | automated PASS historically; physical strict OPEN |
| SAC11 | Fresh history: distinct document, trusted initial nonpersisted pageshow and back_forward; secure initialization and postconditions; reload separately | automated support; formal physical PARTIAL |
| SAC12 | P03 calibration on exact physical configuration, D03/D01 with/without observer, negative reload and separate synthetic rejection; no observer impact | BLOCKED |
| SAC13 | Actual VoiceOver/TalkBack with spoken output, focus, state and authorized six-language matrix | owner reports positive; formal PARTIAL |
| SAC14 | Attributable independent human reviewer, verifies raw evidence, provenance, residual risks and exceptions | BLOCKED |
| SAC15 | Residual risk disposition, explicit contract adoption and release decision separated; no silent waiver | OPEN |

## 3. Risk assessment (qualitative proposed, no numeric probability claim)
| Risk | Severity if realized | Treatment and closure |
|---|---|---|
| R01 stale CV/ATS/PDF on either path | High | SAC02–08 mandatory; any observed leak FAIL; remediate in isolated derivative and rerun |
| R02 no-store removed to force restoration | High | prohibited; retain original headers, no forced flags, no production experiment |
| R03 browser does not restore under unchanged policy | Medium coverage/performance risk, potentially high if true restore security untested | bounded calibrated evidence, direct exclusion reason where available, alternate physical restore coverage; never claim absent restore means secure |
| R04 observer changes eligibility or forges provenance | High | P03 before candidate test; reject synthetic events; stop on discrepancy or overflow |
| R05 A09 background/app switching/OS snapshots | High potential confidentiality impact | define explicit privacy scope and separate physical background/return tests; no blanket confidentiality claim |
| R06 A10 cross-context profile changes during suspension | High potential | isolated two-context synthetic challenge and re-admission design assessment; no unapproved code change |
| R07 A11 logical cleanup vs heap/OS file erasure | Medium-to-high depending threat model | distinguish application control from OS exports/clipboard/heap, document scope and test logical revocation; no zeroization claim |
| R08 A12 pre-paint transient, delayed autofill/focus | High potential | first visible frame and delayed state capture, not just DOM polling; record gaps |
| R09 accessibility or independence missing | High acceptance risk | actual physical screen readers, all required locales and independent reviewer; no substitution by owner statement or assistant |
No new candidate defect confirmed by this assessment. Residual A09–A12 not closed.

## 4. Decision and narrowly scoped exception proposal
Default: preserve original strict physical requirements. If exact configuration cannot restore naturally, record BLOCKED_NOT_OBSERVED, never strict PASS. Before any exception: exact admitted physical candidate, calibrated observer, both fresh history modes fully secure, bounded trials (proposed minimum three clean sessions/mode, record all attempts), actual browser-specific exclusion evidence (not inference from no-store), existing exact-candidate automated strict coverage plus new alternate admitted physical strict restore in both modes, physical accessibility and residual-risk closure. Independent reviewer must evaluate equivalence and scope, and owner must explicitly approve revised contract and exact exception after that review. Exception limited to named browser/OS/version/candidate and evidence digest; expires on candidate/header/browser change or 90 days (proposed), whichever first. Reopen on security failure. No exception if provenance, observer, cleanup, alternate physical coverage, exclusion evidence, independent review or approvals missing. A fresh history PASS never retroactively alters historical PHYS09/10 OPEN. No blanket device waiver. If evidence cannot be obtained, HOLD.

## 5. Executed decision-model checks (synthetic only)
Reference prototype checks provided boolean assertions after evidence verification; does not itself verify evidence, signatures, device identity, per-mode coverage or dates. Not production code and not wired to CI/release. Unknown or absent required facts block; known leakage, unauthorized policy changes or forgery fail. Full restore and fresh alternatives only yield eligibility for later sign-off, never automatic release.
```js
function decide(x){
 const all=a=>a.every(k=>x[k]===true);
 if(x.observedLeak===true||x.policyChanged===true||x.forged===true)return "FAIL";
 if(!all(["identity","provenance","cleanup","asyncFence","urlRevoked","persistence","accessibility","residualReview","independentReview"]))return "BLOCKED";
 if(x.path==="restore"){
  if(!all(["sameDocument","trustedSequence","observerCalibrated","physicalRestore"]))return "BLOCKED";
  return x.otherPathVerified===true?"ELIGIBLE_FOR_SIGNOFF":"BLOCKED";
 }
 if(x.path==="fresh"){
  if(!all(["distinctDocument","trustedFresh","observerCalibrated","automatedRestore","otherPathVerified"]))return "BLOCKED";
  if(x.physicalRestore===true)return "ELIGIBLE_FOR_SIGNOFF";
  if(!all(["exclusionEvidence","boundedTrials","alternatePhysicalRestore","exceptionApproved","revisedContractApproved"]))return "BLOCKED";
  return "ELIGIBLE_WITH_SCOPED_EXCEPTION";
 }
 return "BLOCKED";
}
```
Executed 34/34 expected decisions: three complete synthetic paths (restore, fresh with physical restore, fresh scoped exception); 14 individual missing restore/common requirements; 10 individual missing fresh/exception requirements; 3 explicit hard failures (leak, policy change, forgery); 4 other blocked inputs (unknown path, string boolean, missing identity, owner reports only). 3 eligible, 28 blocked, 3 fail expected and matched. Synthetic fixtures do not certify candidate. The boolean abstraction assumes validated evidence and consolidated coverage; a production implementation would require a strict schema, explicit negative findings, immutable evidence linkage, exception expiry and independent enforcement. Model not adopted. Current actual evidence is BLOCKED, including original strict physical requirement.

## 6. Decision and execution boundary
Assessment/draft and synthetic decision tests SUCCESS; contract adoption NOT APPROVED; original physical gates unchanged; SAC execution not complete. Independent acceptance BLOCKED; Stage 02 PARTIAL; Stage 03 and production HOLD. Next substantive work: evidence intake/independent reviewer and isolated residual A09–A12 verification (not repeated owner functional reports). No code, workflow, existing evidence, headers, deployment, live Supabase, public visibility or security gates changed. One document added on isolated main; verify post-commit diff. Zero new paid resources.
