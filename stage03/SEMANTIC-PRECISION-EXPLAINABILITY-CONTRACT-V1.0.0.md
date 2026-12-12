# Stage 03.09.1 — Semantic precision and explainable ATS acceptance
Status: PARTIAL — proposed contract, not implemented or independently accepted.
Baseline: f985a2d33186d30b87e0b01be12c0cf2e5b6a833, core.js blob 7993bce73192a13da6f05b16e9ce5a74592a2dc8.
Preserve existing regression files and run 49003794071.

## Confirmed source defects and proposed directional matching
Current dictionary collapses these distinct concepts into identical canonical IDs. Proposed rule: specific evidence may support a broader requirement only when justified; broad evidence must never satisfy a specific requirement by itself. Explicit negation, uncertainty and conflicting evidence override inferred credit.
| Family | Broad concept | Specific concept | Required negative control |
|---|---|---|---|
| Excel | spreadsheets | Microsoft Excel | spreadsheets alone cannot match Excel |
| Git | repository hosting / version control | Git | GitHub alone cannot establish Git proficiency |
| CRM | CRM | Salesforce, HubSpot | CRM alone cannot match either vendor; vendors cannot match each other |
| Design | graphic/visual design | Figma, Canva | generic design cannot match either tool; tool mention alone does not establish design proficiency |
| Healthcare | healthcare/patient care | nursing | healthcare alone cannot establish nursing; no inference of licensure |
| Languages | foreign languages/multilingual | bilingual | generic language mention cannot establish bilingual proficiency; explicit languages and levels needed for specific requirements |

Do not silently remove aliases or change score denominators. A new candidate must explicitly version the taxonomy, labels in en/ro/it/de/fr/es, matching contract, score impact and downstream compatibility. Distinguish tool mention from verified proficiency. Unresolved broad/specific cases should be review, not confirmed credit. Independent reviewer must approve directional mappings before final acceptance.

## Explainable score contract
Display heuristic, not official ATS score or hiring probability. Show matched/required counts, 55% skill coverage, 30% filled recognized sections, 15% achievement evidence. Evidence is 100 with qualifying positive action+metric, otherwise 30 (baseline contribution 4.5 points before rounding). Explain excluded/optional/uncertain/negated requirements and no-score state. Do not claim missing skill means candidate lacks it; it means no confirmed match in supplied text. Preserve rounding and current formula until an explicitly versioned change. UI must use text-safe rendering, six-language labels, and clear results on input invalidation. Verify actual integrated UI separately.

## Targeted acceptance
For each family and each of six languages, test broad-to-specific rejection, explicit specific match, negated/uncertain specific evidence, and applicable reverse direction. Include vendor sibling mismatch and multilingual mixed clauses. Freeze expected labels before execution. These are development controls, not independent evidence. Independent reviewers must supply or approve held-out examples without seeing candidate outputs; retain disagreements and all failures. Stage 05 broader benchmark remains separate.
No tests executed or code changed in this contract commit. No final acceptance, no merge, no deployment. Security Lock remains active. Stage 04 HOLD.
