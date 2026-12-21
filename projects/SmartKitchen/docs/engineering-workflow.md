# Engineering Workflow / 研发与验证方法

> This document describes how the project was built and checked, including how AI coding/review assistants were used and where the process still has gaps. It is not a transcript of private agent sessions, and it contains no internal prompts, private repository addresses or tool configuration.

## 1. Development model

SmartKitchen is a personal graduation project. Development combined:

1. **Human-defined scope, constraints and acceptance criteria** — including a hard rule that claimed results must come from current evidence, not the thesis draft or old README.
2. **AI-assisted implementation** — local coding assistants implemented features, refactors, tests and documentation in small scopes.
3. **Separate review passes** — independent reviewer agents checked implementations, code changes and evidence; findings were turned into fixes and regression tests.
4. **Human integration and verification** — the author selected what to accept, ran/checked tests, resolved contradictions and remained responsible for what was claimed.

The AI agents were used as **tools and reviewers**, not as an autonomous team that can certify its own work. In particular, an AI review verdict was not treated as proof: it had to point to a reproducible failure, a test, a log or an exact code anchor.

## 2. Why this project needed a strong verification workflow

The project spans gradient-free/frozen-backbone model evaluation, dataset revisions, emulator behaviour, local storage and network edge states. Many plausible-sounding claims can silently become false:

- an old validation set or pre-clean model can be quoted as “current”;
- a PC metric can be mistaken for a device metric;
- fake-quant agreement can be mistaken for a deployed INT8 result;
- a demo set can look like an accuracy benchmark;
- an offline fallback can look like a successful record;
- a test count can change when the test tree or skip reason changes.

The workflow addresses these with **small scopes, explicit evidence records, negative results and retired-number rules**, not with more optimistic prose.

## 3. Evidence chain used for this portfolio

For each retained claim, the audit checked:

1. **Raw record / log** (evaluation report, test log, benchmark JSON/log, UI verification notes).
2. **Code or test that produced it** (benchmark script, model manifest, test assertions).
3. **Scope** (dataset, class count, hardware/emulator, PC vs server vs client, warm/cold, sample count).
4. **Conflicts** (same metric appearing in older README/papers with a different number).
5. **What it does not show** (generality, real device, production, statistical significance).

Only claims that survived all five were used in [README.md](../README.md) and [benchmarks](../benchmarks/inference-performance.md). Several once-headline figures did not survive and are listed in [project-status.md](project-status.md) as retired.

## 4. Real review findings and repairs (examples)

These examples are kept because they show how review changed the system. They are described at a process level, without publishing internal exploit details or full code.

| Problem found in review | Repair / regression evidence | Lesson |
|---|---|---|
| Late home/recognition responses could overwrite a newer account’s state; account switch left data in shared keys | Request sequence/identity epochs, scoped persistence, stale-response rejection; tests + emulator checks | Async UI state needs an identity/order model, not just `try/catch` |
| Offline recognition UI could imply a successful record; demo mode could mutate real-looking records | Explicit offline notice; demo read-only guards; summary derived from the same daily records; script checks | User trust depends on separating suggestion, confirmation and persistence |
| Local model fallback loaded the same weight twice and could silently hold half precision / override a loaded head | Preserve float32, one weight load; targeted unit test checks dtype/load calls/CUDA visibility | Performance work must preserve model semantics; test the semantics, not just speed |
| Windows line-ending conversion changed model parameter bytes and broke a hash gate | Normalise line endings; keep the expected hash; no “fix” by lowering the threshold | Integrity checks are only useful if you do not weaken them when they fail |
| OTA release build field renaming broke manifest parsing; the UI crashed in one mode due to missing i18n context | Obfuscation keep rules; release field checks; regression tests and emulator screenshots | Release-mode behaviour is a test surface, not a formality |
| History request exceeded the server limit and showed a false “network error”; undo could target the wrong entry | Paginated reads, identity validation, receipt-bound undo; QA with synthetic history | An error message can hide a contract mismatch |
| A missing test dataset caused 9 failures and 1 error | Fixed `SMARTKITCHEN_ROOT`; tests then progressed to 189/192; kept the failure log and the skipped-data reason | Environment failure is not evidence that assertions are wrong; fix the environment, then re-test |
| Token calibration changed 3/500 argmax decisions, violating the “do not change serving top‑1” acceptance line | Calibration was **not enabled**; report kept and flagged for a future full re-evaluation | A calibration improvement is not free if it breaks the acceptance contract |

## 5. Test and release gates

### 5.1 Local evidence at snapshot

- **Client**: 206/206 ArkTS unit tests; static gates for routes, model hashes, release hooks, UI hygiene, demo isolation and photo lifecycle; 198→201→206 test growth across the review period.
- **Backend**: full local test tree **192 passed + 1 skipped** (skip: UEC‑256 dataset absent); 122.6 s / 146.8 s in two recorded runs. The skip is reported, not hidden.
- **Scripts**: route/endpoint consistency, model hash checks, release-hook checks, safety checks; emulator UI verification across representative routes and error/offline states.
- **CI**: private repo Actions disabled so unvetted automation does not run; the workflow is preserved only as non-executable reference text. **No “CI green” claim.**

### 5.2 What is not a continuous gate

- Most performance and accuracy measurements are **manual one-off studies**, not automated regression thresholds. They have small samples and mostly one run.
- Emulator UI verification is scripted partly but requires a configured emulator; it is not real-device E2E.
- There is no automated external accuracy benchmark and no production monitoring.
- The model tests rely on local data roots; a clean checkout without datasets will fail or skip as designed.

## 6. Independent review and adversarial checks

The author used multiple review passes with fresh context, including AI review assistants. Effective behaviours observed:

- **Review against originals, not summaries** — read the actual evaluation report and logs.
- **Challenge headline numbers** — find the dataset/date/denominator and whether the code path matches the claim.
- **Look for silent failure** — fallback paths, test-mode bypasses, exception swallowing, stale files, missing data.
- **Ask “what would make this false?”** — especially around quantisation, OTA, API limits and account state.
- **Require negative results to survive** — do not delete a failed INT8 or QAT experiment because it weakens a narrative.

The limit: these were still AI reviewers. They can share blind spots, be anchored by confident prose and miss real-world conditions. Human ownership and actual tests/logs remain necessary.

## 7. Portfolio preparation workflow

This portfolio was prepared using the same discipline:

1. **Read-only inventory** of local worktrees, private branches and the GitHub account; no modification to original projects/repositories.
2. **Evidence audit** extracting only current, attributable facts; recording conflicts and retired numbers.
3. **Allowlist authoring** — original docs, diagrams and independently rewritten samples; no source tree copy.
4. **Screenshot whitelist** — selected from emulator evidence; synthetic account label removed from the history screenshot; metadata inspected/normalised.
5. **Multi-round audit** — automated secret/privacy scans, metadata review, manual text review, cross-repo leakage review and a fresh-context risk review.
6. **Fresh independent Git history** — new directory, new repo, no old `.git`, no private remotes, no private email; permissions checked before/after any push.
7. **Private upload only** — no public change, no recruiter message, no invitations; public release awaits explicit owner authorization.

## 8. Improvements I would prioritise next

1. Make performance/evaluation reproducible with pinned environments, repeated runs and CI thresholds where feasible.
2. Fix the real-device test plan and perform paired accuracy/latency/memory evaluations before any device claim.
3. Clean the private tree and history in an isolated copy before any original-source release; this portfolio uses an allowlist instead.
4. Turn the emulator QA into a trustworthy E2E suite with artifact logs; keep test hooks strictly release-safe.
5. Resolve or explicitly park board/MQTT, public OTA, online AI and cascade research so product copy stays aligned with reality.
6. Keep a “non-claims” section in future READMEs; it is as useful as the feature list.
