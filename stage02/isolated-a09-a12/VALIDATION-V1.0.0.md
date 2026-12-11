# Stage 02 — A09–A12 Residual Security Risk Validation & Isolated Remediation V1.0.0
Date 2026-12-11. Baseline main 298ef7da835752a6ca3213f9170039228677e316. Derivative EXPERIMENTAL, NOT RELEASED. Security and Remediation Locks retained. Stage 02 PARTIAL, Stage 03/production HOLD.
 
## 1. Exact baseline admission and execution
Downloaded GitHub Actions artifact 16326547773. Independently computed inner ZIP SHA-256 745ce252867d3ebd771a2cb465274a45869c119883169819434381c30f7dae55; exact inventory, 14/14 file digests, 11/11 candidate pins, 8/8 HTML SRI declarations matched MANIFEST.json. Baseline preserved. Node v22.16.0. Attempted headed Chromium 144.0.7559.96 with isolated loopback HTTP server using exact headers; initial navigation refused ERR_BLOCKED_BY_ADMINISTRATOR. No browser results obtained, no policy bypass attempted.
Executed exact baseline and derivative profile-guard.js, core.js, app.js, coordinator.js and pdf-ui.js in fresh Node VM contexts per test, simulated DOM, storage/CacheStorage/IndexedDB, lifecycle events, timers, user activation, PDF render/inspect and URL adapters. Real app/core/coordinator logic, not real browser/native renderer, not actual mobile or independent proof. Tests target proposed stricter requirements, not retroactive failures of historical acceptance matrix.
 
## 2. Differential execution results
| Test | Baseline | Derivative |
|---|---|---|
| Initial clean admission | PASS | PASS |
| Populated synthetic CV/ATS/PDF precondition | PASS | PASS |
| A09 background clears all | FAIL | PASS |
| A09 clean foreground without revival | FAIL | PASS |
| A10 foreign local storage on return denies and preserves data | FAIL | PASS |
| A10 foreign cache name on return denies | FAIL | PASS |
| A10 foreign IndexedDB on return denies | FAIL | PASS |
| A10 storage event while visible locks | FAIL | PASS |
| A10 controller change retains lock | PASS | PASS |
| A10 rejected inspection denies | FAIL | PASS |
| A10 stale admission cannot reopen hidden state | FAIL (no re-admission invoked) | PASS |
| A11 logical preparation/cancellation | PASS | PASS |
| A11 late renderer cannot publish after hide | PASS | PASS |
| A11 mocked Object URL revocation on pagehide | PASS | PASS |
| A12 pagehide clears and hides while suspended | FAIL (new hide/lock requirement) | PASS |
| A12 simulated persisted pageshow clean unlock | PASS | PASS |
| A12 simulated persisted pageshow dirty profile denies | FAIL | PASS |
Baseline 7/17, derivative 17/17; ten differential failures of proposed model checks, not ten confirmed browser vulnerabilities. No physical or strict native BFCache test executed. A11 tested logical behavior only; no heap zeroization, OS file deletion or native Blob revocation proof. A12 CSS lock and event ordering modeled; pre-paint and delayed autofill not established.
 
## 3. Isolated remediation generator
Branch security/stage02-a09-a12-isolated-remediation; generator commit f1e0d954d6d2136489b9f6638c5aea806c9c95f4, path stage02/isolated-a09-a12/derive.py. Git blob 996b3c7f991164bd739b66fb523c251a1b4b7d24 exactly matches local tested generator. SHA-256 caa38d1894c2b65647586fffc9865cd5ca0200c6a47a0a36f1a135d7834934a1. Reproduce with python derive.py baseline derivative MANIFEST.json (baseline is extracted exact inner ZIP; derivative directory must not exist). Generator verifies all 14 baseline digests and creates a separate copy. Five changed files:
- app.js 6d3f95fa4b9741c4a7632cf4dbe8ed5c96a630a339abab29a042a06be69e14df
- index.html 3cf3d12e249583c00fca22a5803e9b63093ef480a3c7d15946b6077241b44daf
- pdf-ui.js f90935646dbff79502da0b9315655fe4df4dc6577550de55db71106ae7c72f41
- profile-guard.js b3f23bbf15d20da19969d4e20030f1bed214bd921a20d0ad367c396025b34456
- style.css 09036da841c4bc6c9f638e01372b97d715a77c221259d157955a371f5d24edc7
Derivative SRI recalculated and checked 8/8. Nine other files byte-identical including _headers (no-store, CSP unchanged), coordinator, core, renderer and fonts. JS syntax check app/guard/pdf-ui passed. No source font distributed in remediation package.
A09: clear all draft fields/CV/ATS/PDF on background; privacy-first design, disruptive if user changes app/tab; requires explicit UX review before adoption. A10: epoch-fenced temporary lock and bounded re-admission, permanent denial on contamination/inspection failure; no deletion of foreign storage. TOCTOU and malicious same-origin code, OS boundaries and real multi-context behavior remain outside proof. A12: hidden sensitive controls/outputs while suspended, clear before re-admission. No claim OS snapshots or pre-paint confidentiality. New lifecycle events internal, never counted as trusted native BFCache.
 
## 4. Local reproducibility package
Worknely_A09_A12_Isolated_Remediation_V1.0.0.zip, SHA-256 4ef3782de0e34a70c867ab3ae1792ca3075711e4ef508dde14539d92644821a9, 27047 bytes, delivered separately in conversation, not uploaded to GitHub. Contains generator, probe.mjs (SHA-256 e2c18d9932add45f5f778578f1ec9911d242be1d5984bd71e93ca0dfe240b7b3), baseline/derivative result JSON, hashes, patch and five modified text assets. Not a complete deployable website. No font files included. Reproduce Node tests using node probe.mjs baseline baseline and node probe.mjs derivative derivative. Test inputs synthetic. 
   
## 5. Acceptance and next substantive validation
Local isolated remediation/model tests SUCCESS; actual browser regression BLOCKED by local environment; formal A09/A10/A12 PARTIAL; A11 logical model PASS, OS/heap boundaries OPEN. Before adopting derivative: repeat full historical matrix, live real-browser lifecycle with actual visibility and two contexts, re-admission race/timeout and normal usability, real renderer/export and native blob URL revocation, actual first-frame and delayed autofill observations, six-language accessibility, physical PHYS09/10/P03, independent review and explicit contract/release decisions. No claim that proposed SAC01–15 is effective. Do not deploy or merge derivative. Original strict physical gate remains OPEN. All baseline files conserved. No live Supabase, header change, production change or paid resources. Post-write compare main and branch.
