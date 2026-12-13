# RC04 V1.0.7 — Evidence consolidation

Candidate workflow commit: 9a3350f46e20ac64d25d4ff77fd719c11b276e47. Run 49143051729. WebKit job 151172189990; Firefox 151172190333; Chromium 151172190354. All successful; exact overlay and 14 pins per engine; 18 semantic cases, 198 API boundary checks, 18 synthetic ledger scenarios. Source reviewed at exact workflow commit: stage06/rc04_v105_overlay.py, stage06/rc04_v105_browser.py and .github/workflows/rc04-v105-cross-engine.yml.

## Scope and residual gates
- PASS: representative semantic parity, page dimensions/count, field preservation and structural denylist on 18 PDFs; not full Cartesian browser coverage.
- PASS: eleven named multimedia methods reject null input with expected error and zero ledger charge. Zero charge is not proof of zero allocation. PDF constructor is invoked before ledger activation in this probe.
- OPEN: preventive coverage of constructor, implicit allocations, internal dispatch and two additional AST sites; require exact source reachability evidence or bounded pre-allocation controls. No universal JS heap guarantee claimed.
- OPEN: independent sandbox effectiveness; launch flag and successful browser startup are not sufficient proof. No privileged observer or policy relaxation authorized.
- OPEN: independent acceptance, not equivalent to independent engine runs. No new test execution or production code change in this consolidation.

Verdict: scoped regression SUCCESS; RC04 PARTIAL. Security Lock remains active. No merge or deployment. Preserve previous failures and candidate identity. Next action: targeted constructor and internal allocation boundary review, followed by only affected regression if candidate changes.
