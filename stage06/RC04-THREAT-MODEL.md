# RC04 — Bounded Threat Model & Acceptance Contract V1.0.0

Status: proposed normative baseline, owner and independent reviewer approval pending.
Candidate jsPDF SHA-256: 5d5a9721a19485b8621c0e73b067e25136e9805cc0ee97d97ce60d26d80bd4ad
Evidence run: https://github.com/adamdenise/worknely-guest-browser-lab/actions/runs/50634202935

## Scope and trust boundary
Guest CV/PDF browser application, untrusted CV text and export parameters, profile transitions, cancellation, timeouts, resource exhaustion, persistent references, dependency integrity, and unauthorized execution or substitution reachable through supported application interfaces. Assume uncompromised browser/OS and trusted delivery origin. Compromised native browser, OS, privileged extensions and physical device access are external risks, not claims of protection. Same-origin script injection and supply-chain compromise remain threats to prevent, not assumed impossible.

## Acceptance matrix
| ID | Required evidence | Current status |
|---|---|---|
| TM01 | Exact 14-file manifest bound to candidate | PASS in referenced CI |
| TM02 | Eight SRI checks per engine; CSP unchanged | PASS in referenced CI for SRI; production policy not independently verified |
| TM03 | Ownership or proven unreachability for every relevant registered allocation | OPEN |
| TM04 | Preventive cumulative application accounting <= 24000000 bytes; not physical process memory | OPEN exhaustive proof |
| TM05 | Normal, exceptional, cancellation and timeout cleanup; no unauthorized persistent references | OPEN exhaustive proof |
| TM06 | 184 behavioral cases per Chromium, Firefox, WebKit | PASS in referenced CI |
| TM07 | Actual cgroup memory.high events, zero OOM, PSS window delta <=32 MiB | PASS in referenced CI |
| TM08 | No reachable unauthorized guard substitution or dynamic execution through supported inputs/interfaces; demonstrate CSP and interface reachability | OPEN |
| TM09 | Independent reviewer validates candidate-bound evidence and residual risks | HOLD |

## Closure rules
Freeze original 604 IDs. Each ID must link to a reproducible proof of ownership, preventive bounds and lifecycle, or a justified proof of unreachability or non-applicability for each property. Shared proofs are permitted only with demonstrated applicability. Static public resources must be bounded and free of private data. No self-reported PASS or test count substitutes for proof. Preserve CSP, profile isolation, and security lock. Re-run affected controls on changes; invalidate evidence when its assumptions change. No deployment authorized. Independent approval and mandatory release checks remain required. This document does not itself close G2 or G5.
