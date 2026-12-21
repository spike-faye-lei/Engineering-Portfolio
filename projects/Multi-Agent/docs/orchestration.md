# Execution Modes and Orchestration / 运行模式与编排

> This is a **sanitized, conceptual description** of the fixed workflows that exist in Hanlin Console. It is not the orchestration source, prompt set, routing table or a specification for building a clone. Thresholds and internal details are deliberately omitted; status claims are limited to what the audit verified.

## 1. One console, three fixed workflows

| Mode | Trigger | What actually happens | What it is not |
|---|---|---|---|
| **Chat** | A single request in the console, `/v1`, or delegate | Route to an installed model → stream response; if the model proposes tool actions, policy decides allow / ask / preview / deny → execute and feed results back, bounded by a small number of rounds | Not an autonomous planner; no task tree or dynamic sub-agents |
| **Council (合议)** | A task explicitly started against the bench | Fixed roles: draft → objective checks → LLM acceptance review → conditional adversarial re-check → targeted repair, repeated within a bound | Not free-form group chat; not a general planner; review is LLM-as-judge, not static analysis or human audit |
| **Duel (对决)** | Two selected candidates and a task, optionally a git project | Two candidates run **serially**; each can work in an isolated git worktree under a jail; patches are frozen, judged blindly, then adopted or discarded by the user | Not parallel development; no automatic merge, conflict resolution, or automatic test/rollback after adoption |

The three modes share the same session/event/audit state and the same application-level permission gate.

## 2. Chat: bounded tool loop

1. A task enters through the console, `/api/delegate`, or `/v1`.
2. The router chooses a model using deterministic signals, a small-model classifier and available historical outcome scores; unavailable models are substituted by an installed alternative.
3. The assistant streams text. If it emits a supported tool action, the permission layer is consulted before anything executes.
4. Outcomes feed back to the same model loop. The loop is capped; interruption and generation cancellation are supported.
5. Text, thinking metadata where available, tool trace, token usage and timing are persisted for the session.

**Design consequence:** tools are not silent side effects of LLM text. Every write/execute/external action passes through the same policy and approval boundary. Tool capability depends on the local environment: some tools rely on external local assets (search scripts, ComfyUI, role directories) and are not portable out of the box.

## 3. Council: fixed-role review and repair

The council is a **fixed protocol**, not an open multi-agent conversation:

1. **Draft** — a routed model produces an initial answer, using the tool loop when appropriate. An optional second proposal/aggregation step can be enabled when more than one model is installed.
2. **Objective checks** — for code, syntax is checked; an optional model-generated test script may be run, and a minimal project test subset may be selected and executed. These outcomes are evidence, not a guarantee.
3. **Acceptance review** — a reviewer role returns a structured pass/fail verdict with issues and a repair hint.
4. **Adversarial re-check** — *only when an available model from a different family can act as advocate*; otherwise skipped. No cross-family model means no second opinion.
5. **Targeted repair** — a fixer role addresses specific issues; guards catch empty/shrinking drafts, repeated advice and convergence; the loop is bounded.

**Honest definition of “independent review”:** this is **LLM-as-judge**, augmented by objective execution signals. It is **not** an independent static analyzer, not a security audit, not external DSH review and not human review. Same-family models can share blind spots; generated tests can be self-confirming. The project records this as a limitation, not a solved problem.

**Cloud fallback:** a configured OpenAI-compatible guest can be consulted only after local council failure/exception. It is not a normal parallel participant, does not receive tools, and no guest was configured in the audited state.

## 4. Duel: serial candidates + isolated worktrees

1. Two candidates and a task are chosen; ordering is randomized for judging.
2. Candidates execute **one after the other**, not concurrently, because the target is a constrained single local GPU.
3. For a git project, each candidate gets a detached worktree and a session jail. The candidate can edit/execute only in its own workspace subject to the same approval policy.
4. The resulting diff is captured as a patch; a judge chooses a winner with a reason.
5. The user can **adopt** the patch with a 3-way apply or **discard** it. A conflict fails explicitly (HTTP 409); there is no automatic conflict resolution and no automatic post-adoption test/rollback.

What is real here: isolated worktrees, diff capture, blind judging, adoption guards and recovery. What is **not**: parallel agents, auto-merge, merge-conflict AI, automatic release.

## 5. Queue, delegation and context (what exists / what does not)

| Area | Actual behavior | Limits |
|---|---|---|
| Task queue | One worker runs queued **council** tasks sequentially; queued/running/done/failed/cancelled states; manual resume of an interrupted run | No automatic retry/backoff; not a general workflow queue; no distributed workers |
| Delegate API | `POST /api/delegate` for chat/team/duel; wait or poll; explicit cancellation | Intended for local integrations; default permission is read-only |
| Context | Bounded recent-message selection with heuristic token/character budget; tool traces and long messages are pruned; optional repo map, playbook, strategy memory and RAG prototypes | Heuristic token counting, not a real tokenizer; research features lack effect evidence; RAG needs a local embedding model and manual index |
| Token/cost budget | Per-message/per-step token and duration counters; optional team token budget can stop a run; coarse USD-style estimate | No real pricing table, provider bill, currency or hard per-request cap; default team budget is unlimited; guest cost is not counted; **do not cite as savings** |
| Failure recovery | Startup reconciliation; generation retry for transient model unload; blank/shrinking draft guards; manual council resume; explicit gen cancel | No persistent step-level checkpoint engine; approvals are in-memory; no queue retry |
| Context/memory experiments | Playbook, strategy memory, RAG, step cache (uncommitted) | Not in the verified core; step cache has no tests and is not part of v0.1.2 |

## 6. What is deliberately not implemented

To avoid inflated “multi-agent” claims, the audited snapshot has **no**:

- autonomous planner / TODO tree / dependency DAG / dynamic sub-task spawning;
- general agent-to-agent message bus, group chat room, or swarm consensus;
- parallel development of multiple candidates or parallel sub-agents;
- independent static analysis / formal verification / external audit engine;
- OS-level sandbox, container isolation or network egress policy;
- automatic merge-conflict resolution, automatic post-adoption verification or automatic rollback;
- distributed task queue, multi-user accounts or multi-tenant authorization;
- guaranteed performance of a particular model or router.

## 7. Why this is still an AI-engineering portfolio

The value is in making model autonomy **operable under constraints**: one local model bench, a bounded tool loop, explicit approval decisions, auditable file changes, review → repair protocols with objective gates, isolated A/B code attempts, and two protocol surfaces that let other tools use the same governed execution. The limits are part of the design story — not an omission to hide.
