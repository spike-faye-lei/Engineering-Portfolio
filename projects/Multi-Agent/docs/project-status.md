# Project Status / 项目状态与完成度

> Snapshot: **2026-12-21**. Audited local branch: `team-console`, HEAD `02a4e5f` = tag **`v0.1.2`** (there is no `v0.1.2` branch). The local branch was **19 commits ahead of `origin/team-console`** at audit time; the remote was not modified. Uncommitted local changes came **after** the tag and are not counted as released features of v0.1.2. The isolated verification copy included those post-tag working-tree files, so the test results characterize that copy, not solely the tag. No source from the original repository is redistributed here.

## 1. Status vocabulary

| Label | Meaning in this portfolio |
|---|---|
| **Implemented & tested** | Code exists in the audited snapshot and relevant automated tests or protocol checks passed in an isolated copy. Does not mean production-ready or real-model-quality validated. |
| **Implemented, limited verification** | Code exists; some paths tested, but important boundaries lack tests, depend on external local assets, or were not exercised in this audit. |
| **Experimental** | Prototype / optional / default-off / research; not part of the core promise or production claim. |
| **Not implemented / not claimed** | No implementation found in the audited snapshot, or explicitly outside the system's scope. |

## 2. Capability matrix

| Capability | Status | What is actually verified | Boundary / not claimed |
|---|---|---|---|
| Routed chat + bounded tool loop | **Implemented & tested** | Tool loop, edit/rollback, protected paths, approvals and P6 regression paths covered by passing tests; fake-Ollama tests exercise delegate/gateway | Not autonomous; 6-round cap; some tools depend on external local assets |
| Four-tier permissions + approval cards | **Implemented & tested** | Permission decision functions, approval lifecycle, command/path guards, jail, result sanitization, audit; 38 security tests + extra tests | Application-level; not OS sandbox; approval state is in-memory; exact rules not published |
| Council (fixed-role review/repair) | **Implemented & tested (logic)** | Fixed pipeline, objective checks, structured verdict, conditional adversarial review, targeted repair, guards; fake-Ollama E2E tests | LLM-as-judge, not static analysis/human audit; no second-family model → adversarial step skipped; not tested with a real multi-model GPU run in this audit |
| Duel + worktree adoption | **Implemented & tested** | Serial candidates, detached worktrees, session jail, diff capture, blind judge, adopt/discard, conflict 409; worktree/adopt/jail tests pass | Serial, not parallel; no auto-merge or auto-rollback after adoption; git-project mode only |
| Model adapter (local Ollama + optional guest) | **Implemented, limited verification** | Unified streaming shape, model listing, substitution, guest-prefix routing; fake-Ollama tests | Real GPU multi-model residency not re-tested; guest path not configured in audited state; no Anthropic/Gemini native SDKs |
| Routing & residency control | **Implemented, limited verification** | Rule + small-model routing + fallback; model lock/residency budget code; routing tests with fake models | No benchmark for routing quality; not a learned router; real-GPU VRAM behaviour not re-measured |
| OpenAI-compatible `/v1` | **Implemented & tested** | 15 tests: models, non-stream, auto route, unknown model, SSE, usage, cleanup, Bearer, tools/function calling, explicit cancel | Narrow endpoints only; `response_format` ignored; `tool_choice` auto only; guest tools unsupported; remote OpenAI clients not re-tested |
| MCP client (external stdio tools) | **Implemented & tested** | 20 tests: protocol, concurrency/id routing, schema checks, Unicode, re-spawn, negative cache, result sanitization | stdio only; operator-configured commands are trusted local processes; no UI management; not an OS sandbox |
| MCP server (6 tools) + DSH edge | **Implemented, limited verification** | Protocol smoke: initialize, tools/list (6 tools), offline isError; JS syntax passes | Real DSH host end-to-end not re-verified; not covered by automated repo tests; docs still listed some verification as pending |
| Sessions / event stream / diff ledger | **Implemented & tested (parts)** | SQLite persistence, cascade delete, archive/replay, WebSocket handshake, diff/revert paths; fake-Ollama run tests | Single-machine in-memory event bus; no multi-worker fan-out; not a full audit-grade event store |
| Task queue + concurrency gate | **Implemented & tested (mechanism)** | Single-worker council queue, bounded generation pool, queue APIs, concurrency tests (5), generation-pool tests (3) | No automatic retry/backoff; queue only council; 7200 s timeout; some queue API paths lack dedicated tests |
| File-change ledger / rollback / backups | **Implemented & tested (parts)** | Write-ahead backup, syntax rollback, shadow snapshots, diff/revert UI data; P6 regression tests | No guarantee against external side effects; restore paths not exhaustively tested |
| Context / memory management | **Experimental / partial** | Recent-message pruning, repo map, playbook, strategy memory, RAG prototype exist | Heuristic character/token estimate, no real tokenizer; RAG needs local embedding model; effect not evaluated |
| Token/cost budget | **Partial** | Token/time stats per message/step; optional council token budget can halt; crude USD-style estimate | Default budget unlimited; no real pricing/bill/provider usage/currency; guest cost not counted; no hard per-request cap |
| Local + cloud model collaboration | **Optional / partial** | `guest:` in `/v1`; cloud consult only after local failure if guest configured; no guest in audited state | Not normal hybrid routing; guest no tools; no cloud cost/approval/retry policy; not validated here |
| Failure recovery | **Partial** | Startup reconciliation; model-unload retry; blank/shrinking draft guards; manual council resume; explicit gen cancel | No durable workflow checkpoint engine; no queue retry; approvals lost on restart |
| Vitals / runtime health | **Experimental, default off** | Signals/detector/session/faults code; 12 tests with fake clock/LLM | Default disabled; no production effect evidence; fuzz/demo claims not re-run |
| Image generation | **Experimental, external** | HTTP client to local ComfyUI; `IMG` tool path; image-path traversal test only | Requires local ComfyUI + specific weights; not tested in this audit; uncommitted parameterisation; not core |
| RAG / playbook / strategy / self-distillation | **Experimental / partial** | Code present; some strategy-memory tests; not part of core | Not effect-validated; not included in claims |
| Step cache / IM bridge | **Uncommitted, untested** | Present only as local uncommitted work after `v0.1.2` | Not counted; IM bridge has a config-default safety issue per audit; excluded |
| Mobile wrapper / desktop packaging | **Partial, not re-verified** | pywebview shell, PyInstaller spec, Capacitor wrapper exist; packaging prior evidence | Real mobile/packaged app not re-run; mobile identifiers had privacy issues; not showcased |
| CI | **Configured locally, not verified remotely** | Local workflow: pytest, JS syntax, coverage, FACTS; some checks non-blocking | Remote runs not confirmed; E2E absent; `.mjs` not syntax-checked; FACTS non-strict; coverage non-blocking |
| Automated browser E2E | **Not verified** | One Playwright mobile smoke file exists (38 lines) | Not run in audit; not in CI; cannot be counted as passed |
| Autonomous planner / memory-of-work / agent swarm | **Not implemented / not claimed** | No planner/DAG/general agent message bus found | Do not describe as general multi-agent platform |
| Production security / multi-user / distributed scale | **Not claimed** | — | Single-user local design; no tenant auth/RBAC, no distributed queue, no sandbox |

## 3. Git and release state

| Item | Audited fact |
|---|---|
| Branch / HEAD | `team-console` at `02a4e5f`; tag `v0.1.2` points to the same commit |
| Remote baseline | `origin/team-console` at an older commit; local **ahead 19**, behind 0 |
| Tags | `v0.1.0`, `v0.1.1`, `v0.1.2` |
| Tracked delta vs origin | 401 files changed, +49,573 / −1,872 (includes tests, docs, mobile, frontend, backend, research artefacts) |
| Uncommitted / untracked work | Modified `backend/main.py`, `backend/imagegen.py`, `requirements.txt`; untracked `backend/imbridge.py`, `team-console-im.cmd`, `.tmp-aigc-check/`; all **after** v0.1.2 |
| Latest untracked work | Mostly uncommitted: event-loop to_thread fixes, step cache, delegate `session_id`, image ratio/batch, IM bridge, websockets dependency. None counted as v0.1.2 features. |
| Privacy state of original history | Not publication-ready: local paths, identifiers and runtime artefacts require cleanup; details are in the owner's private acceptance report. This portfolio does not reuse that history. |
| License of original project | MIT (a pseudonymous copyright line); third-party and upstream inspiration need review before republishing original source. This portfolio is independent and all-rights-reserved. |

## 4. What is missing before this could be shown as a runnable project

1. Rotate local credentials and complete source-hygiene cleanup/history review in an isolated copy before any push of original source.
2. Commit or drop the uncommitted changes as reviewable changes, each with tests; the current tree is not v0.1.2.
3. Make the protected-path test portable; make FACTS strict; fix the CI gaps (E2E, `.mjs`, coverage thresholds).
4. Re-run real Ollama/GPU workflows on the author's machine and record model names/hardware/limits; do not reuse old GPU claims.
5. Validate the DSH host integration end-to-end and the optional MCP server under a real harness.
6. Define a clear external license/NOTICE position for upstream-inspired parts (MCP design, image client, design references).
7. Reconsider any production/security claims: the current architecture is a local, application-level, single-user tool.

The portfolio is intentionally **private-first** and stops at this review gate.
