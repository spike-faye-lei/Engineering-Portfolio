# Engineering Workflow / 工程方法与 AI 协作

> This document describes how the project was developed and verified — not only what was shipped. It intentionally avoids internal prompts, agent personas, session content, routing policy and private work logs.

## 1. Development context

Hanlin Console is a personal project. Its development used a **local AI-assisted workflow**: AI coding agents worked on bounded implementation, refactoring, test-generation and review tasks; the author set goals, selected approaches, integrated changes and retained responsibility for verification and release decisions.

What that means in practice:

- **AI coding was a tool, not a claim about the product.** The product is the console that organises models into review/repair workflows; it is not evidence that an autonomous multi-agent team independently built itself.
- **Review was layered**: automated tests, objective checks (syntax, project tests), a different model family where available, and a human owner making final decisions. The limitations of LLM-as-judge appear in [orchestration.md](orchestration.md).
- **The worklog is private.** Personal agent sessions, internal prompts, local paths and tool configuration are not reproduced. Only the reusable engineering practices are summarised.

## 2. What worked: testable seams

### 2.1 Fake model and MCP servers make integration reproducible

The strongest engineering investment was not another prompt. It was a test harness that makes model workflows run without a GPU:

- a process-internal **fake Ollama** that emits NDJSON streaming chunks, answers classification prompts, supports model listing/residency and tool-call frames;
- a **fake MCP child process** for subprocess protocol and concurrency tests;
- fake clocks/fault injection for the experimental health detector;
- HTTP-level tests through FastAPI test clients for the OpenAI gateway and delegate surface.

This turns multi-step, failure-prone paths (routing, tool loop, approvals, council, duel, worktree adoption, cancellation) into ordinary repeatable tests. **It does not prove real-model output quality**; it proves the software paths around models behave as specified.

### 2.2 Security and permission behaviour is tested as functionality

Tests cover token/CSRF/Host assumptions, command/path boundaries, protected locations, approval resolution, worktree jail, result sanitization and blocked overwrite paths. The exact test suite is not included here; the audit measured **38 security tests** and **20 MCP-client tests** passing in the isolated copy.

The lesson is not “we have tests, therefore secure”. It is: **policy decisions are code paths and should be exercised by automated tests**; a manual-only permission design will drift.

### 2.3 Change safety is designed around recoverability

Writes are preceded by backups; Python edits are syntax-checked and rolled back on failure; search/replace is all-or-nothing; shadow snapshots and a file-change ledger support review/revert. These features were motivated by real failure modes, not added as decorative checkboxes.

### 2.4 A small, explicit protocol beats an implicit agent graph

The three workflows are deliberately constrained:

- chat is one routed model with bounded tools;
- council is a fixed role sequence with explicit pass/fail repair;
- duel is two isolated candidates with explicit adoption.

This makes state observable, tests tractable and failure mode understandable. It also avoids claiming an autonomy level the implementation does not have.

## 3. Evidence culture and its gaps

### 3.1 What the audit re-ran (isolated copy)

- **187 tests collected** → **186 passed, 1 skipped** in 89 s with `OLLAMA_MODELS` pointing to the legacy model path expected by one test.
- In the default environment, the same suite produced **185 passed, 1 failed, 1 skipped**. The single failure was `test_protected_path`: the test asserts a hard-coded legacy model-drive path that did not exist in the audit environment. Pointing the environment variable at that path makes it pass; it is a test-portability issue, not evidence that path protection as a whole is broken.
- **15 gateway tests**, **20 MCP-client tests**, **38 security tests** passed; frontend JS syntax passed; the MCP server's protocol smoke returned six tools.
- **Strict FACTS anchor check failed with three drifts** in the current working tree — caused by uncommitted changes shifting code anchors. CI invokes the checker without `--strict`, so this would not have failed the configured CI step. That is a real verification gap, not a badge to display.

### 3.2 CI and evidence gaps

The repository contains a local CI workflow (pytest, frontend syntax, coverage, FACTS). In the audited state:

- remote CI execution was **not verified**;
- coverage is configured as non-blocking;
- E2E is not part of CI and was not run in this audit;
- the `mjs` MCP server was not covered by the JS syntax step;
- FACTS is non-strict in CI;
- no benchmark is in CI.

These are honest limitations. A production version would make the objective gates **fail-closed** where they matter and record a remote run; this project does not claim that yet.

## 4. How AI-assisted work was reviewed

The project used repeated review rounds (the original worklog records several R3–R6 passes and a P6 root-cause repair). Reusable patterns from that practice:

1. **Give reviewers a concrete failure, not a vibe.** A reported issue must map to a reproducible path, test or code anchor.
2. **Do not accept a review verdict without evidence.** Tests, logs or a trace are required; an LLM saying “looks good” is not evidence.
3. **Fix root causes, not the screenshot.** The P6 repair fixed underscore stripping, directory auto-healing and a drive-root loop, with six regression tests.
4. **Separate implementation from verification.** An agent that wrote a patch is not the only source of truth for whether it works; independent tests and a separate audit pass were used.
5. **Record negative results.** A failed approach is evidence; it should not disappear from the repo narrative.

### What would be improved next

- make the protected-path test environment-agnostic (no hard-coded machine path);
- make FACTS strict once anchors are regenerated;
- add CI steps for `.mjs`, E2E and a smoke benchmark;
- split uncommitted changes into reviewable commits with tests;
- remove or quarantine sensitive worklogs/experimental run data from the source tree;
- ensure token authentication is on by default in every documented launch path.

## 5. What this demonstrates for an AI engineering role

- designing bounded tool loops and review/repair protocols instead of relying on model magic;
- turning permission, audit and rollback requirements into concrete code and tests;
- building local test infrastructure that exercises multi-process/multi-protocol flows without a GPU;
- distinguishing LLM-as-judge from independent verification;
- reporting failed or unverified results accurately — including in this portfolio.

The portfolio itself was prepared with the same evidence-first discipline: read-only source review, isolated tests, allowlist export, metadata checks and an adversarial privacy review. The source project's private logs and prompts are not part of the artefact.
