# Hanlin Console

**A local-first multi-model coding console** — it turns a small bench of local LLMs into a governed engineering workflow: route → draft → review → repair, with human approval and audit boundaries around tool use and file changes.

[简体中文](README.md) · [English](README_EN.md) · [Architecture](docs/architecture.md) · [Execution modes](docs/orchestration.md) · [Safety boundaries](docs/safety-and-permissions.md) · [Status](docs/project-status.md) · [Security](SECURITY.md)

> **Portfolio edition.** This is a sanitized engineering case study for job applications, **not a runnable product**. The original orchestration core, internal prompts, model-routing policy, tool protocol/safety rules, configuration, sessions, task history, API credentials and IM bridge are not included. The UI image comes from an isolated copy with **synthetic demo data** (watermarked); the model registry was a local stub and **no real model inference was executed**.
>
> Formerly Team Console / 天团控制台; this portfolio uses **Hanlin Console**. Snapshot: 2026-12-21. Feature scope is baselined on the original `v0.1.2` tag; the verification copy also included post-tag uncommitted working-tree changes (tested only, not claimed as released features). The original source is not public.

## What it is — and what it is not

**It is** a single-machine, local-first multi-model coding console. The current implementation gives a small model bench three **fixed workflows**:

- **Chat**: model routing (rules / small-model classifier / outcome scoring) + a bounded tool loop + approvals and audit.
- **Council**: draft → acceptance review → adversarial re-check when an independent model is available → targeted repair, repeated to a pass or a bound.
- **Duel**: two candidate models answer or edit code **serially** in isolated worktrees → blind judge → optional patch adoption or discard.

**It is not** a general multi-agent framework, autonomous planner, DAG task orchestrator, agent group chat/swarm, parallel multi-agent development platform, OS-level sandbox, or distributed scheduler. There is **no** open-ended planner, dynamic role generation, automatic conflict resolution, or production multi-tenancy.

This boundary is part of the portfolio: it shows how autonomy is constrained by approvals, auditability and rollback in a real single-user tool — not marketing “multi-agent” language.

## Interface

![Hanlin Console home screen (isolated copy + synthetic demo data)](assets/screenshots/hanlin-console-synthetic-demo.png)

*Isolated copy + synthetic session titles + local stub model registry. The `合成演示数据 · SYNTHETIC DEMO` badge was added after capture. **Not real task history and not model output.** Provenance and limits: [assets/screenshots/README.md](assets/screenshots/README.md).*

## Engineering capabilities

| Capability | Actual status | Evidence and limits |
|---|---|---|
| Local model access + normalized streaming | Implemented | Local Ollama pool + optional OpenAI-compatible guest; one normalized streaming shape; see [Architecture](docs/architecture.md) |
| VRAM residency and model substitution | Implemented (mechanism) | Serialized load/unload locks and fallback for constrained local memory; **not re-tested on a real GPU in this audit**; not distributed scheduling |
| Tool loop and file-change ledger | Implemented | Read/edit/write/run/image/role/MCP tools; 6-round cap; write-ahead backup, syntax rollback, diff and revert ledger |
| Four permission tiers + approvals | Implemented and tested | Read-only / plan / per-call ask / trusted auto; approval cards, timeout, deny, cancel; **application-level**, not an OS sandbox |
| Fixed-role Council pipeline | Implemented and tested | Syntax/test gate + LLM acceptance review + conditional adversarial re-check + targeted repair; **not** static analysis or a human audit |
| Isolated Duel + patch adoption | Implemented and tested | Serial candidates, detached worktrees, blind judge, `adopt/discard`; conflicts fail explicitly (409); **not** parallel development or auto-merge |
| OpenAI-compatible API | Implemented and tested | `/v1/models`, `/v1/chat/completions` (SSE, tool calling, explicit cancel, concurrency gate); narrow: no embeddings/audio/responses |
| MCP edges | Implemented / partially verified | External stdio MCP client (20 tests); 6-tool MCP server (protocol smoke passed); **real DSH host end-to-end not re-verified** |
| Integration tests (re-runnable in the private audit copy) | Implemented | Fake Ollama / fake MCP / fake clock; isolated copy: 187 collected, 186 passed + 1 skipped with the expected model-dir environment; fixtures are not shipped in this portfolio; details below |
| Vitals / image generation / IM / step cache | Experimental or uncommitted | Default-off / external ComfyUI / uncommitted and untested; **outside core claims** |

## Engineering highlights

### 1. A local model bench, not an API wrapper

One normalized streaming interface serves chat, council, duel and the external gateway. For constrained local VRAM there is a re-entrant model lock, residency budget, load/unload ordering and same-family substitution. Routing combines **engineering rules + a small-model classifier + historical outcome scores**; it is **not** a learned router, and routing quality has no benchmark here. No “optimal dispatch” claim is made.

### 2. Autonomy inside approval and rollback boundaries

- Four permission tiers are an explicit decision table: read-only, plan (preview only), per-call ask (approval card), trusted auto.
- Command allowlists, destructive-command and interpreter-escape checks, protected paths, duel worktree jails, tool-result sanitization and audit records apply **before execution, regardless of tier**.
- Write-ahead backup, automatic rollback on Python syntax failure, all-or-nothing multi-block SEARCH/REPLACE, and a per-change revert ledger.
- **Honest boundary**: these are application-level policies, not containers or OS isolation. Trusted-auto explicitly gives up per-call confirmation. The complete rules are not published, so they cannot serve as a bypass guide.

### 3. A review → repair loop, not “multi-agent” theatre

Council mode uses fixed roles: draft → objective checks (syntax, model-generated tests executed for real, selected project tests) → structured acceptance review → adversarial re-check when an independent model family is available → targeted repair. Repair is bounded by convergence, repeated-issue, empty/shrinking-output and round guards; on failure it stops and keeps the current result.

**Explicitly:** the reviewer/adversary is **LLM-as-judge** — not independent static analysis, external security audit or human review. With no second model family, adversarial re-check is skipped. Model-generated tests can be self-confirming and do not replace independent verification.

### 4. Duel: serial candidates, isolated worktrees, explicit adoption

The two candidates run **serially** (not in parallel), each inside a detached git worktree under a session jail. Their output is frozen as patches, judged blindly, then explicitly adopted (`git apply --3way`) or discarded. Conflicts return 409; there is no automatic conflict resolution, merge or rollback.

### 5. Two ecosystem edges: OpenAI `/v1` and MCP

- The `/v1` gateway covers non-streaming and SSE streaming, tool calling, Bearer/local-token auth, explicit `gencancel` and bounded generation concurrency; 15 tests pass. It does not implement the full OpenAI surface.
- External MCP stdio servers become tools under the same approval and audit model; id-routed responses, subset schema validation, crash re-spawn and negative caching are covered by 20 passing tests. The MCP server exposes 6 tools with a passing protocol smoke; real DSH-host end-to-end remains to be re-verified.

### 6. Integration tests that run without a GPU

A real HTTP stack plus in-process fake Ollama (NDJSON streaming, classifier, tool calls, VRAM unload) and fake MCP child processes make routing, delegation, gateway, tool loop, approvals, council and duel testable on CPU. **Those fixtures live only in the private audit copy of the original project; this repository does not include them, so a reader cannot re-run the 187 tests here.** Passing tests does not establish real-model quality or real-GPU performance.

## Verification snapshot

**Isolated copy, 2026-12-21.** Tracked files + uncommitted changes were copied to an independent directory (no `.git`, `config.json`, `tasks.db`, `outputs`, `backups`, `eval` or `vitals` run data). The original project was not modified.

| Check | Result |
|---|---|
| Pytest (expected model-dir environment) | **186 passed, 1 skipped** (89.0 s; `OLLAMA_MODELS` set to the legacy model path expected by the test) |
| Pytest (default environment, no override) | 185 passed, **1 failed** (`test_protected_path`: the test hard-codes a legacy model-drive path; not a general failure of path protection), 1 skipped |
| OpenAI gateway / MCP client / security suites | 15 / 20 / 38 tests passed |
| Other checks | 0 frontend JS syntax failures; MCP server protocol smoke passed; strict FACTS check found 3 anchor drifts caused by uncommitted changes |
| CI state | Local workflow file exists for pytest / JS syntax / coverage / FACTS; **remote runs not verified**; coverage is non-blocking; E2E is not in CI; FACTS is non-strict. |
| Not run | Real GPU/Ollama generation, real DSH host, Playwright E2E, P6 experiment re-runs, production concurrency/performance |

Full method, failure attribution and unverified items: [benchmarks/verification-evidence.md](benchmarks/verification-evidence.md). **Do not cite historical CHANGELOG “all green” or performance figures as current.**

## Repository map

- [docs/architecture.md](docs/architecture.md) — components, boundaries and data flow (sanitized, conceptual)
- [docs/orchestration.md](docs/orchestration.md) — the three real workflows and their limits
- [docs/safety-and-permissions.md](docs/safety-and-permissions.md) — permission/approval/audit design and non-claims
- [docs/engineering-workflow.md](docs/engineering-workflow.md) — how AI coding agents assisted development while human decision and verification responsibility stayed with the author
- [docs/project-status.md](docs/project-status.md) — completed, experimental, uncommitted and unverified work
- [benchmarks/verification-evidence.md](benchmarks/verification-evidence.md) — tests, CI, FACTS and evidence boundaries
- [code-samples/README.md](code-samples/README.md) — two independently rewritten teaching samples (permission table, SSE wire format)
- [assets/diagrams/system-architecture.svg](assets/diagrams/system-architecture.svg) — architecture diagram
- [COPYRIGHT.md](COPYRIGHT.md) · [SECURITY.md](SECURITY.md) · [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)

## Role

**Sole author and maintainer (personal project):** product definition, architecture, backend/frontend implementation, tool and permission boundaries, tests/evidence and release engineering. AI coding agents assisted with implementation, refactoring and cross-review; **adoption, integration and final verification responsibility remained with the author**. This portfolio does not present the capabilities of AI tooling or upstream frameworks as team experience, nor does it present the original project as a completed production system.

## License and boundaries

- This showcase repository is an **all-rights-reserved** portfolio artifact and grants no open-source license; see [COPYRIGHT.md](COPYRIGHT.md). The original Hanlin Console repository is MIT-licensed; this repository does not bulk-copy its source.
- Third-party names/frameworks/interfaces/icons are attributed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- **Not claimed:** autonomous multi-agent planning, automatic task decomposition/DAG, parallel development, independent audit/sandbox, production security, real-GPU performance, 181/174 “all green”, verified CI, or cloud-production results.
- This repository contains no runnable console or interface to the author’s machine/accounts/private repositories. Do not treat diagrams as run instructions. Report security issues privately per [SECURITY.md](SECURITY.md).
