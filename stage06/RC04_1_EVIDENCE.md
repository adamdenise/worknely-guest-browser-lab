# Stage 06.04.1 — PARTIAL
Historical Stage 06.03 run 49016103138 job 150766473926: exact pins 14/14; RO and DE multipage 2/2 PASS. Original artifact 16326547773 inner ZIP SHA256 745ce252867d3ebd771a2cb465274a45869c119883169819434381c30f7dae55.
Historical Stage 06.04: 34 PASS, 1 FAIL (reported synchronous timeout bypass, 10 ms configured, 53.83 ms measured, PREPARED). Preserve historical failure; no rerun of historical suite.
Original coordinator SHA256 88da8c55830f46dacec56ee13e7d57e3531f4ee6c18b14ae91beb75e8ccb1fac.
Patched coordinator SHA256 1e5117e87e459f17625704a05b41275ec761c3e91bf6d9a1e768aa8ba3b54705.
Local Node 22.16.0 deterministic injected-clock regression output:
```
render PASS
inspect PASS
throw PASS
```
Each scenario checks TIMEOUT, no take, and subsequent successful preparation and take. This is logical deadline admission, not physical interruption.
Browser attempt blocked at navigation: net::ERR_BLOCKED_BY_ADMINISTRATOR. No browser controls executed. RC03–RC08 real browser acceptance OPEN; RC05 hard interruption OPEN. CSP worker-src none unchanged. PDF-F08, full parity, cross-engine OPEN. Security Lock active. No merge/deployment or ATS change. Patch is additive reconstruction script, not production integration.
