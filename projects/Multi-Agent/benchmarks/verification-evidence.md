# Verification Evidence / 验证证据与测试口径

> **What was run:** the tracked files **plus uncommitted changes** of the audited worktree were copied to an isolated directory (`audit-copies/team-console`, no `.git`, `config.json`, `tasks.db`, `outputs`, `backups`, `eval` or run logs). Tests were run there; the original project was not modified. This page reports the actual results, including a failure and the gaps.
>
> **What was not run:** real GPU/Ollama inference, real DSH-host end-to-end, Playwright E2E, remote GitHub Actions, coverage measurement, P6 experiment re-runs. No result below should be read as evidence for those.

## 1. Test environment

| Item | Value |
|---|---|
| Date | 2026-12-21 (Asia/Shanghai) |
| Host | Windows 11; Intel Core i9‑13900HX; 16 GB RAM; RTX 4060 Laptop present (not used by these tests); Python 3.12 interpreter available; `PYTHONUTF8=1` |
| Source | Isolated copy of tracked worktree + uncommitted modifications, without local config/databases/logs |
| Data dir | Temporary `TC_DATA_DIR`; no real task DB or credentials |
| Command | `python -m pytest -q -p no:cacheprovider --basetemp=<copy>/.pytest-tmp` |
| Test collection | **187 tests** from 13 modules (168 functions before parametrisation) |
| Duration | 86.08 s (default env run); 89.00 s (env-overridden run) |

## 2. Results

### 2.1 Headline: 186 passed + 1 skipped, with an environment caveat

| Configuration | Result |
|---|---|
| `OLLAMA_MODELS` set to the legacy model directory expected by the test | **186 passed, 1 skipped, 0 failed** (89.00 s) |
| Default audit environment (`OLLAMA_MODELS` pointing at a different model directory) | **185 passed, 1 failed, 1 skipped** (86.08 s) |

The single failure in the default environment was:

```text
backend/tests/test_smoke.py::test_protected_path
assert m._protected_path(<legacy model-drive path>) is True
```

The test hard-codes a legacy model-drive path; in the audit environment `OLLAMA_MODELS` pointed elsewhere and the config had no extra `protected_paths`. The same test **passes** when `OLLAMA_MODELS` is set to that expected path (verified individually and in the full run above). The sibling assertion for the Windows system directory passes; this is a test-portability issue, not a general failure of the path-protection function. We did not edit the original test.

The skipped test is the real-Ollama smoke (`test_ollama_smoke.py`): Ollama was not running. It is not a passed test.

### 2.2 By module

| Suite | Collected | Relevant claim |
|---|---:|---|
| `test_security.py` | 38 | Security/path/command checks |
| `test_smoke.py` | 65 | Core smoke, editing/rollback, approvals, worktree, etc. (contains the environment-dependent path test) |
| `test_vitals.py` | 12 | Experimental health signals with fake clock/LLM |
| `test_mcp_plugins.py` | 20 | MCP client: protocol, schema, concurrency, re-spawn, negative cache |
| `test_openai_gateway.py` | 15 | `/v1`: models, streaming, tools, auth, cancel |
| `test_delegate.py` + `test_delegate_e2e_fake.py` | 10 + 5 | Delegate API and fake-model E2E |
| `test_concurrency.py` + `test_gen_pool.py` | 5 + 3 | Bounded concurrency and generation pool |
| `test_p6_rootcause.py` | 6 | Regression tests for the P6 root-cause fixes |
| `test_extra_security.py` | 4 | Additional security regressions |
| `test_eval_guard.py` | 3 | Evaluation guardrails |
| `test_ollama_smoke.py` | 1 | Real Ollama smoke (skipped: offline) |

**Passing these tests establishes software-path behaviour under fake models/fixtures.** It does not establish real model quality, real-GPU performance or production security.

## 3. Other checks executed

| Check | Result |
|---|---|
| `node --check frontend/js/*.js` | 14 files, 0 failures |
| `node --check dsh-skill/hanlin/tools/hanlin-mcp.mjs` | Passed (note: the CI JS step only matches `*.js`, so it would not cover this file) |
| MCP server stdio protocol smoke | `initialize` / `tools/list` / offline `tools/call`: `serverInfo.name=hanlin`, version 0.1.2, **6 tools**; offline status returns `isError` with a Chinese message; stdout remained valid JSON-RPC |
| Strict FACTS anchor check | **exit 1** — 16 strong anchors checked, 3 drifted: two delegate anchors and `run_team` moved in `backend/main.py` because of the uncommitted changes. The tag's anchors were valid; the current worktree is not clean. |
| Coverage | Not measured in this audit; CI config uses a `continue-on-error` coverage step. Do not quote historical 38% / 43% coverage as current. |

## 4. CI reality check

`.github/workflows/ci.yml` in the original tree defines Windows CI with pytest, JS syntax checks, coverage and FACTS. In the audited state:

- Remote Actions runs were **not verified** (audit was offline/local; private remote).
- Coverage is configured as non-blocking (stale comment may say otherwise).
- FACTS is invoked **without `--strict`**; the checker only warns on drift and exits 0. The three current drifts would therefore not fail the configured step. This is a verification gap.
- `.mjs` files are not checked by the JS syntax glob.
- There is **no E2E, Playwright or benchmark step** in CI.
- `tests-e2e/mobile.spec.js` exists (one 38-line mobile-viewport smoke) but was not run; it is not in CI.
- No claim of “CI green” is made.

## 5. What the audit did not verify

- Real local Ollama generation, GPU residency, multi-model concurrency or long-run stability.
- Real DSH host integration of the MCP server.
- Browser E2E / actual click-through of the console UI. The screenshot in this portfolio is from an isolated copy with synthetic data and a local stub registry; it is a static capture, not an E2E pass.
- P6 real-model re-run gate, evaluation studies, fuzz results or “237-cell” figures from old demo material.
- Performance numbers from historical CHANGELOG (e.g. health latency, team runtime, busy-zero time, token savings). They are not reproduced and are not used as evidence.
- Data migration/rollback of the original task DB; no real session/log data was copied into the test copy.
- Coverage or security scanning of the original full history (outside this test-focused audit; see the acceptance report for source-tree hygiene findings).

## 6. Interpretation for recruiters

A credible engineering signal here is not “all tests green”. It is:

1. **Integration paths are testable without a GPU** via fake model/MCP processes. The test suite exercises real HTTP and subprocess plumbing around model behaviour.
2. **Security behaviour is written as tests**, not only prose: permission guards, path checks, jail, result sanitization and approvals have explicit coverage.
3. **A test can expose an environment assumption.** We report the 185 vs 186 distinction rather than hiding it, and recommend making the hard-coded path a fixture/env variable.
4. **CI has real gaps** (non-strict FACTS, optional coverage, missing E2E/mjs). A mature next step is to make the gates fail-closed and publish the remote run.

Reproduction is intentionally limited: this portfolio does not ship the original source tree, test harness or config. The audit's isolated copy and raw logs stay in private working data.

## 7. Tests of this portfolio artifact

Separately from the source-project audit, the showcase itself was checked on 2026-12-21 (Python 3.11/pytest, Node 26 in our environment):

| Command / scope | Result |
|---|---|
| `python -m pytest code-samples/orchestration -q` | **32 passed** (26 permission-table cases + 6 SSE cases) |
| `python -m pytest tests/ -q` | **8 passed** — links, file whitelist, secret/PII patterns, PNG metadata, SVG active-content checks, bilingual anchors |
| Combined `python -m pytest code-samples/orchestration tests/ -q` | **40 passed** |

These artifact tests validate the portfolio's links, data hygiene and independently written examples. They are not tests of the original Hanlin Console and are not counted in the 187 source tests.
