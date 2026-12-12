# Stage 02 — Final Evidence Consolidation & Formal Acceptance V1.0.0

Date: 2026-12-12
Validated source commit: 4b9d977b169f13daf3d55b67aa899cf9ca3fd914
CI: https://github.com/adamdenise/worknely-guest-browser-lab/actions/runs/48992162983
Branch: security/p01-residual-closure

## Scope and verdict
P01.02.6 and R04.1 automated acceptance: SUCCESS for executed controls under the explicitly revised security-first history traversal criterion. R04 evidence consolidation: completed for run 33. Stage 02 overall: conditional on reconciliation of the historical physical-device and independent acceptance requirements with the exact final candidate; this report does not assert external certification or unverified historical controls. Stage 03 HOLD; Security Lock active; production deployment not authorized.

## Verified CI evidence
### test (firefox) — success
https://github.com/adamdenise/worknely-guest-browser-lab/actions/runs/48992162983/job/150688985569

- Set up job: success
- Run actions/checkout@v4: success
- Run actions/setup-python@v5: success
- Admit exact historical candidate: success
- Overlay exact RC1 files and verify manifest: success
- Apply isolated RC2 privacy overlay: success
- Apply isolated RC3 autofill overlay: success
- Run pip install playwright==1.56.0: success
- Run python -m playwright install --with-deps firefox: success
- Run python stage02/p01/a12.py firefox /tmp/candidate: success
- Run python stage02/p01/a09.py firefox /tmp/candidate: success
- Run python stage02/p01/a10.py firefox /tmp/candidate: success
- Run python stage02/p01/a11.py firefox /tmp/candidate: success
- Native history lifecycle diagnostic: success
- Minimal observer comparison: success
- Independent native WebKitGTK: skipped
- Independent Firefox WebDriver: success
- Post Run actions/setup-python@v5: success
- Post Run actions/checkout@v4: success
- Complete job: success

```text
firefox POSITIVE_CALIBRATION 0 /3
firefox AUTHENTIC_RESTORES 0 /3
firefox POSITIVE_CALIBRATION 0 /3
firefox AUTHENTIC_RESTORES 0 /3
FIREFOX_SECURITY_PATH 0 FRESH_HISTORY_DOCUMENT
FIREFOX_SECURITY_PATH 1 FRESH_HISTORY_DOCUMENT
FIREFOX_SECURITY_PATH 2 FRESH_HISTORY_DOCUMENT
```

### test (webkit) — success
https://github.com/adamdenise/worknely-guest-browser-lab/actions/runs/48992162983/job/150688985735

- Set up job: success
- Run actions/checkout@v4: success
- Run actions/setup-python@v5: success
- Admit exact historical candidate: success
- Overlay exact RC1 files and verify manifest: success
- Apply isolated RC2 privacy overlay: success
- Apply isolated RC3 autofill overlay: success
- Run pip install playwright==1.56.0: success
- Run python -m playwright install --with-deps webkit: success
- Run python stage02/p01/a12.py webkit /tmp/candidate: success
- Run python stage02/p01/a09.py webkit /tmp/candidate: success
- Run python stage02/p01/a10.py webkit /tmp/candidate: success
- Run python stage02/p01/a11.py webkit /tmp/candidate: success
- Native history lifecycle diagnostic: success
- Minimal observer comparison: success
- Independent native WebKitGTK: success
- Independent Firefox WebDriver: skipped
- Post Run actions/setup-python@v5: success
- Post Run actions/checkout@v4: success
- Complete job: success

```text
webkit POSITIVE_CALIBRATION 0 /3
webkit AUTHENTIC_RESTORES 0 /3
webkit POSITIVE_CALIBRATION 0 /3
webkit AUTHENTIC_RESTORES 0 /3
NATIVE_RC3_RESTORE PASS 0 {'href': 'http://127.0.0.1:33935/index.html', 'id': '8f5dca4cf5597dabbba001e4630c084c', 'events': [{'type': 'pageshow', 'persisted': False}, {'type': 'pagehide', 'persisted': True}, {'type': 'pageshow', 'persisted': True}], 'errors': 0, 'nav': 'navigate', 'ready': 'complete'}
NATIVE_RC3_RESTORE PASS 1 {'href': 'http://127.0.0.1:33935/index.html', 'id': '3e633442491aa6be9f6b8029f191438d', 'events': [{'type': 'pageshow', 'persisted': False}, {'type': 'pagehide', 'persisted': True}, {'type': 'pageshow', 'persisted': True}], 'errors': 0, 'nav': 'navigate', 'ready': 'complete'}
NATIVE_RC3_RESTORE PASS 2 {'href': 'http://127.0.0.1:33935/index.html', 'id': '35187e56d0fac0a7eeea7d616931862e', 'events': [{'type': 'pageshow', 'persisted': False}, {'type': 'pagehide', 'persisted': True}, {'type': 'pageshow', 'persisted': True}], 'errors': 0, 'nav': 'navigate', 'ready': 'complete'}
GTK_TEMPORAL_COVERAGE True 0 samples 235 max_gap_ms 16.44 span_ms 2002.305
GTK_TEMPORAL_COVERAGE True 1 samples 284 max_gap_ms 12.987 span_ms 1998.693
GTK_TEMPORAL_COVERAGE True 2 samples 293 max_gap_ms 14.636 span_ms 1999.062
GTK_TEMPORAL_COVERAGE False 0 samples 294 max_gap_ms 11.477 span_ms 1999.199
GTK_TEMPORAL_COVERAGE False 1 samples 293 max_gap_ms 10.87 span_ms 2001.404
GTK_TEMPORAL_COVERAGE False 2 samples 291 max_gap_ms 11.053 span_ms 1995.389
```

### test (chromium) — success
https://github.com/adamdenise/worknely-guest-browser-lab/actions/runs/48992162983/job/150688985773

- Set up job: success
- Run actions/checkout@v4: success
- Run actions/setup-python@v5: success
- Admit exact historical candidate: success
- Overlay exact RC1 files and verify manifest: success
- Apply isolated RC2 privacy overlay: success
- Apply isolated RC3 autofill overlay: success
- Run pip install playwright==1.56.0: success
- Run python -m playwright install --with-deps chromium: success
- Run python stage02/p01/a12.py chromium /tmp/candidate: success
- Run python stage02/p01/a09.py chromium /tmp/candidate: success
- Run python stage02/p01/a10.py chromium /tmp/candidate: success
- Run python stage02/p01/a11.py chromium /tmp/candidate: success
- Native history lifecycle diagnostic: success
- Minimal observer comparison: success
- Independent native WebKitGTK: skipped
- Independent Firefox WebDriver: skipped
- Post Run actions/setup-python@v5: success
- Post Run actions/checkout@v4: success
- Complete job: success

```text
chromium POSITIVE_CALIBRATION 3 /3
chromium AUTHENTIC_RESTORES 3 /3
chromium POSITIVE_CALIBRATION 3 /3
chromium AUTHENTIC_RESTORES 3 /3
```

## Acceptance interpretation
R01: Playwright functional navigation checks passed; Firefox and WebKit Playwright positive BFCache calibration remains 0/3 in both modes and is not represented as a native restoration. Native gates executed successfully. Chromium authentic restoration 6/6 across modes.
R08: native Firefox fresh history document 3/3, not BFCache restoration; native WebKitGTK authentic restoration 3/3. Revised criterion authorized by owner.
R07/R04.1: six WebKitGTK visual scenarios, 1690 samples, maximum measured inter-sample gap 16.440 ms versus 50 ms limit. No detector-triggering exposure in sampled frames. Sampling cannot exclude shorter exposures, sub-threshold patterns, or behavior outside tested environments. WebKitGTK is not physical iOS Safari.
Manifest verification steps succeeded on all engines. This is CI evidence, not an independently recomputed full historical manifest audit.
No application or security policy changes are made by this report. Historical physical-device evidence and external acceptance must be reconciled before unconditional Stage 02 closure. No repeat of passing controls is required unless evidence applicability or integrity fails.
