# P01.02.5.1 — Proposed eligibility acceptance contract
Status: PROPOSED / NOT ADOPTED. Existing strict contract remains controlling.
Baseline: run 48841405455; Firefox neutral max-age 3/3, no-cache 3/3, no-store 0/3; RC3 0/3 authentic and 3/3 field cleanup. Native GTK 3/3 authentic with observer; without injected observer GET delta 0/3 with cache on and one GET per trial with cache off.
No-store is a demonstrated factor on neutral fixtures, not proof of sole RC3 cause.
## Gates
- Preserve exact RC3 manifest, CSP, no-store, original main and production lock.
- Retain all original FAIL results and strict assertions. Rerun 60 behavioral and 42 RC3 hash checks.
- Calibrate positive and negative controls per engine and configuration. Failed calibration means inconclusive eligibility, not acceptance.
- Authentic path requires same document, ordered trusted lifecycle events, cleanup, no unauthorized storage/network, readmission, and no visible sensitive state.
- Independent comparison requires no injected lifecycle listeners, matching time origin and HTTP evidence, negative fresh-document control. Time origin is corroborative, not a unique document identifier.
- Synchronous DOM and animation-frame samples are diagnostics, not compositor or OS snapshot proof. Require independently calibrated visual capture and physical evidence before prepaint acceptance.
- Fresh path requires new document, no revived data, storage/network and delayed autofill/focus checks. It is not equivalent to strict BFCache success.
- Firefox exclusion requires bounded reproducible trials, policy comparison, investigation of other candidate factors, secure fresh path, alternate admitted physical strict restoration, independent review and explicit owner approval.
- Playwright WebKit discrepancy remains open until calibrated or independently explained; no silent substitution.
- Stage 02 PARTIAL, Stage 03 HOLD, production LOCKED. No waiver granted.
