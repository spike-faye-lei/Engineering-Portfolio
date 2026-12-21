# Test Methodology and Evidence / 测试方法与证据口径

> Test counts are only meaningful with the tree, date, environment and skipped tests attached. This page records how the portfolio's claims were checked, what is reproducible in this repository (only the small examples/integrity tests) and what remains available only as private evidence.

## 1. Evidence snapshot

| Area | Result | Environment / date | Where it lives |
|---|---|---|---|
| Client unit tests | **206 / 206** passed | HarmonyOS ArkTS/Hvigor local run, 2026‑12‑21; 203 static `it()` cases + 3 support cases registered in `List.test.ets`; emulator project, not real-device E2E | Private client worktree + evidence archive; screenshots and summary in this portfolio |
| Client static gates | Route checks 20 pages; model hash pass; release hooks pass; UI static check 0 findings; homepage/safety/photo checks 11–20 scenarios | Local Node/Python/Hvigor scripts, 2026‑12‑20/21 | Private evidence; described in [inference-performance.md](inference-performance.md) and [project-status.md](../docs/project-status.md) |
| Backend tests (full local test tree) | **192 passed, 1 skipped** | 2026‑12‑20; ~122.6 s; skip = UEC‑256 dataset missing; pytest full tree 25–26 test files | Private backend integration tree; **not included here** (the sanitized snapshot carries only a 3-file/11-test subset) |
| Backend earlier runs | 9 failed + 1 error + 179 passed + 1 skipped (missing dataset root) → 187 passed/3 skipped → 189 passed/1 skipped → 192 passed/1 skipped | Same day; configuration/skips changed with data/env; assertions were not weakened | Private logs; useful evidence of honest iteration, not a claim of “always green” |
| Emulator UI verification | Representative 20 routes and selected states; offline, permission, history/undo, cooking, chat-fallback, demo and OTA flows | API 24 x86_64 emulator; some checks use synthetic accounts / fixtures | Private screenshot archive; five reviewed screenshots + one model-lab image in this repo |
| Code sample tests in this repo | **26 passed, 1 skipped** (Python) + **6 passed** (Node) | Our isolated environment, 2026‑12‑21; skip = symlink creation not permitted; pytest basetemp must be writable | `code-samples/`; reproducible here |
| Portfolio integrity tests | **8 passed**; combined sample + integrity run: **34 passed, 1 skipped** (Python) | Local, 2026‑12‑21 | `tests/test_portfolio_integrity.py` |

## 2. How claims were counted

### 2.1 Tests

- A test counted only if it was collected and executed in the stated tree; skipped tests are reported separately.
- The **192** backend result refers to the complete local backend integration test tree, **not** to this portfolio and not to the 3-file sanitized snapshot. There is no claim that a reader can run 192 tests from this repository.
- The client **206** count comes from the 2026‑12‑21 Hvigor run. Earlier counts 177/198/201/206 correspond to earlier states; only 206 is used for this snapshot.
- Tests use local datasets for some paths; a missing dataset may cause a skip (e.g. UEC‑256) or an early failed run if the data root is misconfigured. The skip is retained in the status, not converted to a pass.
- Test execution happened on the actual local project in private worktrees, not on a production deployment. No production test coverage is claimed.

### 2.2 UI evidence

- Screenshots were captured from the **x86_64 emulator**, not a retail phone.
- The 25-image dish demo and the async 100/10 stress are **functional self-tests**, not accuracy or performance benchmarks.
- Only screenshots listed in [assets/screenshots/README.md](../assets/screenshots/README.md) are published; broader release evidence (200+ screenshots) was not wholesale audited and is not included.

### 2.3 Performance and model metrics

See [inference-performance.md](inference-performance.md) and [model-evaluation.md](model-evaluation.md). Key counting rules:

- report **n** (samples), mean / P50 / P95 where recorded; P95 is nearest-rank for the 30/472-image runs;
- distinguish **cold start**, **first request**, **warm client**, **warm server** and **pure encoder**;
- distinguish **PC validation**, **emulator UI**, **internal serving**, and **real phone** (not measured);
- note single-run, single-image/scenario, 3/4-member, CPU shim and internal-set limitations;
- do not treat demo-set hits or synthetic stress results as accuracy;
- no p-value or confidence interval is claimed for the 25-class headline (none was recorded in the audited evidence).

## 3. What is covered by tests in the private project

Broad areas: API contracts, auth/JWT/revocation, upload validation and decompression-bomb guards, log scrubbing, face module (not verified end-to-end), member/DB migration rollback, model CPU fallback/dtype, model manifest path containment, meal analysis fallbacks, history and pagination boundaries, client request scopes/guards/safe stores, OTA manifest/download/generation logic, demo isolation, route/model-hash/release-hook gates.

Not covered by automated tests: real phone hardware (camera, TTS, low memory, widget), live external LLM replies, production HTTPS reverse proxy, public OTA end-to-end, real-user multi-device concurrency, long-duration soak/leak tests, security penetration testing, legal/privacy compliance.

## 4. What we validated for this portfolio itself

Because this repository contains documentation, diagrams, screenshots and small samples rather than a runnable product, its own checks focus on different properties:

- code samples run in an isolated Python/Node environment and test their stated invariants;
- all relative Markdown links/images resolve;
- no executable/weight/dataset/credential file types or unsafe archive content are present;
- image metadata/PNG chunks are inspected; SVG has no scripts or external links;
- secrets/PII patterns and cross-repo leakage are checked separately during the multi-round audit (see the acceptance report, not published raw scanner output).

This is not a substitute for the source project's tests; it is the quality gate appropriate to a **curated showcase**.

## 5. Known gaps in source verification

1. **No remote CI** — Actions are disabled on the private repo; local runs only.
2. **No continuous performance/evaluation gate** — benchmarks are manual one-off runs; no regression thresholds.
3. **Limited sample sizes** — 30/472-image runs and 49 meal images are small; 04R-A is one image per scenario, single concurrency.
4. **No real hardware** — no retail phone and no MCU board; all “device” claims are emulator/PC.
5. **Test tree not included** — the 192-test backend and 206-test client suites cannot be reproduced from this portfolio.
6. **Old numbers and documents remain in the private archive** — retired/forbidden values are quarantined by an internal number ledger; the private tree still needs cleanup before any source release.
7. **Read-only audit** — this portfolio preparation did not re-train or re-run full evaluation; it transcribed and cross-checked existing evidence and re-ran only the small portfolio samples/integrity checks.

## 6. Reproduce this repository's checks

From the repository root (Python 3.11+ with pytest installed; Node 18+):

```bash
python -m pytest code-samples/backend/test_model_delivery.py code-samples/inference/test_recognizer_contract.py -q
node --test code-samples/client/request_guard.test.mjs
python -m pytest tests/ -q
```

If your environment hits a Windows temp-directory permission error, pass a writable `--basetemp` (as we did in the audit). The symlink test may skip on restricted Windows; that is reported, not hidden.
