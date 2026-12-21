# Architecture / 架构说明

> **Read this as a sanitized architecture case study, not a deployment guide.** It describes the real component boundaries of Hanlin Console at the audited snapshot while omitting internal routing tables, prompts, thresholds, complete tool rules and any machine-specific configuration. See [the architecture diagram](../assets/diagrams/system-architecture.svg) for the one-page view.

## 1. Scope and non-goals

Hanlin Console is a **single-machine, single-user, local-first** coding console. It connects a local Ollama model pool (and optionally a user-configured OpenAI-compatible guest) to a governed tool loop, a fixed-role council pipeline and an isolated duel workflow.

| In the current design | Not in the current design |
|---|---|
| Local FastAPI process + WebSocket event stream | Hosted multi-tenant service, user accounts or RBAC |
| SQLite task/session/event/audit state | Distributed database, distributed task queue or message broker |
| Bounded tool loop with application-level policy | OS/container sandbox, kernel isolation, network egress firewall |
| Fixed-role review/repair loop; serial two-candidate duel | Autonomous planner, task DAG, agent swarm, parallel multi-agent development |
| OpenAI-compatible `/v1` narrow surface and MCP stdio edges | Full OpenAI API, arbitrary plugin marketplace or remote MCP transport |
| Local VRAM residency control | Multi-GPU or multi-host scheduling |

The design is intentionally **single-process for the control plane**: routing decisions, approvals, running generations, event subscriptions and queue state live in one local server. This makes audit and event ordering simpler; it also means a process restart loses in-flight approvals and that long-running or multi-worker scale-out would require redesign.

## 2. Context / 系统上下文

```text
User ── browser / desktop shell ─┐
                                 ├─ HTTP /api/* + WebSocket /ws ─┐
External client ── /v1 or delegate ┘                             │
                                                                 ▼
                                         FastAPI control plane (single process, loopback)
                                          ├─ session / run / event / audit state (SQLite)
                                          ├─ task modes + queue + generation pool
                                          ├─ tool executor + permission/approval gate
                                          ├─ file-change ledger + backups
                                          └─ model gateway (normalized streaming)
                                                         │
                             ┌───────────────────────────┼────────────────────────────┐
                             ▼                           ▼                            ▼
                     local Ollama pool        optional OpenAI-compatible        external MCP stdio
                     (default loopback)       guest (explicit config only)      servers (explicit config)
```

The **desktop shell** (`app.py`) is optional: with pywebview available it opens a native window; otherwise it can fall back to a browser. It starts/embeds the local FastAPI server on `127.0.0.1` by default. Any LAN exposure requires an explicit opt-in host setting and an access token; the default deployment is loopback only. There is no public hosted deployment.

The **frontend** is a zero-build ES-module application served by the same FastAPI process. It owns presentation and local view state only; server state is authoritative for runs, messages, events, diffs and audit records. The UI provides the three execution modes, permission selector, approval cards, event/step views, diff/workbench views and model/task status panes.

## 3. Control-plane components

### 3.1 API boundary and local access controls

The same process serves `/api/*`, `/ws` and the OpenAI-compatible `/v1/*` edge. The local security baseline includes loopback-by-default binding, token checks for protected APIs, CSRF/Host checks, per-client rate limiting, WebSocket origin/token handling and LAN token handling limited to loopback requests. The current implementation is **application-level** protection, not a sandbox.

Important boundary from the audit: token enforcement depends on launch configuration. The desktop launch path enables a default; a direct backend launch can omit token protection. This is a deployment boundary, not a production-ready default for arbitrary servers; the portfolio does not reproduce the configuration.

### 3.2 Sessions, runs, events and persistence

SQLite stores the console's local state: sessions and messages, team runs and steps, task-queue items, contest/diff records, file-change records, events, audit entries, model statistics and optional research tables. Task output files, backups and shadow snapshots live under the local data directory.

Events are pushed to connected browsers over WebSocket. The stream is a local event bus, **not** a durable message queue: some events are recorded, while in-memory buffering/ordering and process lifetime bound what a reconnecting client can replay. This is adequate for one local UI; it would not support multi-worker fan-out without a redesign.

### 3.3 Task execution

There are three explicit modes rather than a general planner:

- **Chat** — route a request to an installed model, then run a bounded tool loop when tools are enabled. Each requested tool action goes through policy/approval, is executed (or denied/previewed), and its result is fed back to the model.
- **Council** — a fixed sequence of roles with objective checks, LLM acceptance review, conditional adversarial re-check and targeted repair. The loop is bounded by rounds and convergence/repetition/empty-output guards; failure yields the current result rather than an unbounded retry.
- **Duel** — two candidate models work serially; for git projects each receives an isolated worktree and a session jail. The candidates are judged blindly and their patch may be adopted or discarded with explicit user action.

See [orchestration.md](orchestration.md) for the actual flow and non-claims.

### 3.4 Queue and concurrency

A **single-worker** task queue can hold council tasks and run them one at a time. A bounded generation pool limits concurrent model calls; the `/v1` gateway has its own semaphore. The queue supports queued/running/done/failed/cancelled states and manual resume of an interrupted council run, but it has **no automatic retry or backoff** and is not a workflow engine. Process restart marks unfinished work as failed for deliberate recovery rather than silent resumption.

### 3.5 Governance and file-change ledger

Before a mutating tool runs, the application consults its permission policy. Writes are backed up; Python edits get a syntax check and rollback on failure; multi-block search/replace is all-or-nothing; a shadow snapshot and per-change ledger support inspection and revert. Approval decisions, tool calls and outcomes are recorded in an audit trail.

The public docs deliberately do **not** publish the complete allow/deny lists, protected-path algorithm, jail implementation or command parser rules. These are security-sensitive and environment-dependent. The design principle is described in [safety-and-permissions.md](safety-and-permissions.md).

### 3.6 Model gateway

`llm_stream`-style normalization presents local and guest models behind one streaming result shape. Local calls go to Ollama; calls prefixed for a guest use the operator-configured OpenAI-compatible endpoint. A routing layer combines deterministic signals, a small-model classifier and historical outcome scores; same-family fallback substitutes an installed model when a chosen model is unavailable. A model lock serializes load/unload decisions to avoid competing models exhausting constrained local VRAM.

**Limits:** routing quality has no benchmark; the default model roster must match what is installed; historical scores only cover the paths that record outcomes; the guest path does not support tool passthrough and is used only as a fallback after local failure when configured.

### 3.7 Protocol edges

- **OpenAI-compatible `/v1`** — `GET /v1/models`, `POST /v1/chat/completions` (non-streaming and SSE), `tools` / `function calling` passthrough to compatible local models, Bearer or local-token auth, explicit generation cancellation and concurrency limits. Not implemented: embeddings, audio, responses API, `response_format`, full `tool_choice` semantics, guest tool passthrough.
- **MCP client** — operator-declared stdio servers become tools in the model's tool loop, under the same permission/approval path. Transport is stdio only; the operator's configured command is a trusted local process, not a sandboxed plugin.
- **MCP server** — a thin stdio JSON-RPC wrapper exposes six console operations (`status`, `chat`, `team`, `duel`, `result`, `cancel`) for a harness such as DSH. The protocol smoke passed; a real DSH-host end-to-end session was not re-verified in this audit.
- **HTTP delegation** — `/api/delegate` exposes chat/team/duel with wait-or-poll semantics and supports explicit cancellation. It is intended for local integrations, not public exposure.

## 4. External dependencies and experimental edges

| Area | Current relationship | Portfolio treatment |
|---|---|---|
| Ollama | Local model runtime; default target; not bundled | Reference only; no model weights |
| Optional OpenAI-compatible guest | Operator-configured endpoint/key; fallback only; no guest configured in audited state | No endpoint, key or account data |
| MCP servers | Operator-declared stdio commands | No configuration or server binaries |
| ComfyUI / image model | Image generation depends on a local ComfyUI service and specific weights | Experimental; no claim; not included |
| Local skills/agents directories, search scripts | External local assets that some tools depend on | Not bundled; not a clone-and-run feature |
| Vitals monitoring | Experimental stream-health signals/detector, default off | Mentioned as research; no effect claim |
| RAG / playbook / strategy memory / step cache | Research or partial enhancements; step cache uncommitted | Not counted as verified core capabilities |
| IM bridge, mobile wrapper | Uncommitted / unverified respectively | Excluded from claims and screenshots |

## 5. Trust boundaries and failure modes

1. **Local browser ↔ local server**: loopback default; token/CSRF/Host checks when enabled. LAN mode is explicit, plain HTTP and intended only for trusted networks. It is not hardened for hostile networks.
2. **Server ↔ model/tool layer**: local models and external MCP servers run with the privileges of the user account. The policy layer can require approval or deny actions, but it cannot contain code that the user explicitly runs outside those controls.
3. **Server ↔ optional cloud guest**: only explicitly configured guests receive data; in the audited state no guest was configured. A cloud credential would be stored in local configuration; the portfolio exposes none.
4. **File system**: write-ahead backups, worktree isolation and path checks reduce accidental damage; they do not replace OS permissions, backups or source control. Duel adoption can conflict and fail; conflict resolution remains manual.
5. **Process failure**: approvals are in-memory; in-flight runs are reconciled at startup; the council can be manually resumed. The queue has no durable retry engine.

## 6. Evidence boundary

This architecture is reconstructed from the audited project (2026-12-21) and uses evidence discussed in [project-status.md](project-status.md) and [verification-evidence.md](../benchmarks/verification-evidence.md). The original implementation is a single large backend module; it is intentionally not published. No source in this portfolio is a runnable copy of the control plane.
