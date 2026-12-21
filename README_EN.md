<sub>[中文](README.md) · [English](README_EN.md)</sub>

![Engineering Portfolio — AI systems, built to be verified](screenshots/portfolio-hero.svg)

# Engineering Portfolio · spike-faye-lei

**AI systems, built to be verified.**

I am an independent developer and AI application engineer working across AI engineering, full-stack development, edge AI, model optimisation and multi-model systems. This portfolio is not a collection of ideas. It is a record of the trade-offs I made in real projects: which models to use, where they run, how they are measured, what happens when they fail — and which claims should not be made.

Every exhibit is inside this repository and can be read without access to any private repository. **It does not include original source trees, model weights, training or evaluation data, core algorithm implementations, internal prompts or configuration, real user records or credentials.**

> **30-second summary** — Two complete cases: **SmartKitchen** (an AI kitchen and nutrition assistant built with HarmonyOS NEXT, FastAPI and on-device ncnn; 93.76% internal validation for the four-member serving ensemble, 92.27% PC-evaluated for the distilled student, and a true INT8 trial that failed at 1/25 and was rejected, with the negative result kept); and **Hanlin Console** (a local-first multi-model coding console with fixed-role review/repair, serial isolated duels, four permission tiers, approvals, rollback and OpenAI/MCP edges). A small set of developer tools for DeepSeek Harness completes the picture.

## 🎬 Portfolio walkthrough

[![Watch the ~75-second portfolio walkthrough](demos/demo-poster.png)](demos/engineering-portfolio-walkthrough.mp4)

[▶ Watch / download the walkthrough (MP4)](demos/engineering-portfolio-walkthrough.mp4) · [Captions and production notes](demos/README.md) · [GIF preview](demos/preview.gif)

This is an original **engineering walkthrough video**, built from approved UI screenshots, original architecture diagrams and typographic motion, with an original ambient bed and on-screen English captions. It is **not a live screen recording, and no real model inference was run**. Every number in it follows the same scope as the tables below and the full evidence in [benchmarks/](benchmarks/README.md).

## Stack and focus

| Area | Evidence in this portfolio |
|---|---|
| **AI engineering / model optimisation** | Heterogeneous ensembles, distillation, internal evaluation protocols, quantisation failure analysis; 93.76% / 92.27% / INT8 1/25 with complete scope |
| **Full-stack** | FastAPI + SQLite + JWT backend, ArkTS/ArkUI client, permissions, approvals, file ledger and rollback, SSE and an OpenAI-compatible edge |
| **Edge AI** | HarmonyOS NEXT client; PC-evaluated distilled student; FP32 ncnn emulator verification; signed model delivery and generation rollback (experimental) |
| **Multi-agent / multi-model systems** | Routed chat, fixed-role review/repair, serial isolated duels, bounded tool loops and human approval; explicitly not an autonomous planner or swarm |
| **Software engineering and developer tooling** | Evaluation scope, isolated re-runs, retained negative results, path/permission boundaries, auditable change; DSH plugins with build-time consistency checks |

**Technologies actually used here (only those supported by the work)**: Python · JavaScript/TypeScript · ArkTS · SQL; FastAPI · SQLite · JWT; PyTorch · CLIP · DINOv2 · YOLO11L-seg (research) · MobileNetV3 · ncnn; HarmonyOS NEXT / ArkUI; Node.js built-in test runner · pytest; HTTP/SSE · OpenAI-compatible APIs · MCP stdio/JSON-RPC; Git · Chrome DevTools Protocol (capture/verification tooling).

---

## Selected work

### 01 · SmartKitchen — from one photo to a recorded meal

> **AI kitchen and nutrition assistant** · HarmonyOS NEXT client + FastAPI backend + on-device inference · personal graduation project, independently developed

A local-first nutrition assistant for HarmonyOS NEXT: photo → on-device recognition → user confirms ingredients and portions → meal and nutrition history → reports, recipes and guided cooking. The app uses **FP32 ncnn** on the device path and separately evaluated a **MobileNetV3‑Large v10 distilled student** on PC. Server ensemble and on-device student are different paths with separate evidence; they are never merged into a single “accuracy”.

| Today | On-device recognition | Nutrition history |
|---|---|---|
| <img src="screenshots/01-smartkitchen-today.png" width="200" alt="SmartKitchen today screen"> | <img src="screenshots/02-smartkitchen-on-device-recognition.png" width="200" alt="On-device recognition and portion confirmation"> | <img src="screenshots/03-smartkitchen-nutrition-history.png" width="200" alt="Nutrition history screen"> |

<sub>Screenshots come from HarmonyOS API 24 x86_64 emulator verification; the synthetic account label in the third image was removed. They are not retail-phone or production screenshots.</sub>

| Evidence | Result | Scope that must travel with it |
|---|---:|---|
| 25-class dishes · 4-member serving ensemble | **93.76% Top‑1** (2,511 / 2,678) | **Internal validation**, not general-world accuracy; the fourth member requires a local CLIP JIT cache |
| On-device student v10 (MobileNetV3‑Large) | **92.27% Top‑1 / 98.66% Top‑3** | Same 2,678 internal images, **PC evaluation**; not device accuracy |
| On-device ncnn · emulator demo set | **24 / 25**; UI average **80 ms** | API 24 x86_64 emulator; the demo set is not an accuracy estimate; includes first image, excludes first model load; not a phone |
| True ncnn INT8 attempt | **1 / 25** → rejected, FP32 restored | ≈4.35 MB PC-quantised artifact collapsed on the emulator; **not deployed**; no INT8 speed or accuracy-parity claim |
| Whole-meal segmentation (49 images) | Set-level F1 **0.503** vs 3×3 grid 0.364 | Small selected sample, 14 classes; per-image paired p=0.0077; not production accuracy; missing weights fall back to grid |

**What I did**: product and interaction definition, ArkTS client and FastAPI backend integration, model evaluation and on-device integration, performance and test evidence, documentation and release boundaries. AI coding and review assistants were used during development; decisions, integration and final verification remained mine.

**Engineering highlights**: comparing the ensemble and distilled student on the same internal set; model delivery with an allowlist, resolved-path containment and raw manifest bytes; path-safe OTA signing, generation rollback and blacklist (experimental, default off); client scope/epoch and stale-response guards; 206/206 ArkTS unit tests and a 192 passed + 1 skipped backend test record; and unedited negative results.

**Read more**: [Full case](projects/SmartKitchen/README_EN.md) · [中文完整案例](projects/SmartKitchen/README.md) · [AI engineering](projects/SmartKitchen/docs/ai-engineering.md) · [Edge–cloud design](projects/SmartKitchen/docs/edge-cloud-design.md) · [System architecture](architecture/smartkitchen-system.svg) · [Model decisions](architecture/smartkitchen-ai-decisions.svg) · [Model evaluation](benchmarks/smartkitchen-model-evaluation.md)

---

### 02 · Hanlin Console — a local bench of models, turned into an auditable engineering pipeline

> **Local-first multi-model coding console** · FastAPI + native Web front end + local model runtime · ~187 tests in the private audit copy

Hanlin Console is not an “autonomous coding agent platform”. It organises a small bench of local LLMs into three **fixed workflows**: routed chat with a bounded tool loop and approvals; a fixed-role **council** (draft → acceptance review → conditional adversarial review → targeted repair); and a serial, isolated **duel** between two candidates (blind judge, adopt/discard, explicit 409 conflict). Tool execution, file edits and protocol edges pass through permission and audit layers.

![Hanlin Console synthetic demo screenshot](screenshots/07-hanlin-console-synthetic-demo.png)

<sub>The UI image comes from an isolated copy with a local stub model registry and five synthetic sessions, watermarked `合成演示数据 · SYNTHETIC DEMO`; no real model inference was executed.</sub>

| Dimension | Actual state |
|---|---|
| Permissions and approvals | Four tiers: read-only / plan / ask / trusted-auto; hard blocks take precedence; approval, timeout, denial and cancellation; **application-level**, not an OS sandbox |
| Multi-model orchestration | Routing + bounded tool loop; fixed-role council; serial candidates + detached worktrees; **no parallel development or auto-merge** |
| Audit and recovery | Pre-write backup, rollback on syntax-check failure, diff/file ledger, P6 regression; pending approvals do not survive restart |
| Protocol edges | OpenAI-compatible `/v1` (SSE, tool calling, cancellation, concurrency gate; 15 tests); external stdio MCP client (20 tests); 6-tool MCP server (protocol smoke) |
| Test evidence | 187 collected; **186 passed + 1 skipped** with the expected model-dir environment; **185 passed + 1 failed + 1 skipped** in the default environment (failure: a hard-coded legacy model-drive path). Re-run only in the private audit copy; this repository does not ship the fixtures |
| Honest limits | “Independent review” is **LLM-as-judge**, not static analysis, human review or external security audit; adversarial review is skipped without a second model family. Real GPU/Ollama, real DSH host and E2E were not re-run; remote CI is unverified |

**Engineering highlights**: tool loop and permission boundaries; a hard block evaluated before any trust tier; file-level rollback and audit ledger; fake‑Ollama / fake‑MCP integration tests on CPU; serial isolation instead of pretend-parallelism; and writing “what it does not do” into the product and documentation.

**Read more**: [Full case](projects/Multi-Agent/README_EN.md) · [中文完整案例](projects/Multi-Agent/README.md) · [Safety boundaries](projects/Multi-Agent/docs/safety-and-permissions.md) · [Orchestration](projects/Multi-Agent/docs/orchestration.md) · [System architecture](architecture/hanlin-console-system.svg) · [Verification evidence](benchmarks/hanlin-verification-evidence.md)

---

### 03 · Developer tooling and the DSH ecosystem

![Developer tooling: DSH plugins](architecture/other-projects.svg)

- **dsh-harmonyos-arkts** — a HarmonyOS NEXT / ArkTS development and code-review plugin for DeepSeek Harness: two skills, 15 reference documents and 18 eval cases. A sidebar panel is generated from the real skill files at build time; `build-client.mjs --check` guards against drift between panel data and the knowledge baseline. The public plugin is CC BY‑NC 4.0 and is not an official Huawei product. The audited snapshot has no formal test suite; knowledge freshness is a maintenance risk.
- **dsh-draft-counter** — a very small DSH Web plugin: a live Unicode code-point count in the composer toolbar, click to toggle characters/lines, hover for lines/paragraphs, theme tokens and zh/en locale. Eight files, ~6.9 KB; no standalone tests or licence statement in the audited snapshot. Included for range, not as a core claim.

**Read more**: [Other-Projects](projects/Other-Projects/README_EN.md) · [中文](projects/Other-Projects/README.md)

---

## Architecture: one shared delivery spine

![Portfolio architecture — three project families, one shared engineering spine](architecture/portfolio-overview.svg)

The three project families share one engineering method, not three unrelated showcases:

- **Contract first** — define input, state and boundaries before features: typed recognizer contracts, permission decision tables, SSE wire format, raw manifest bytes.
- **Preserve provenance** — model delivery returns manifest bytes without re-serialising them, so the signed SHA scope is not silently changed; every evaluation carries its set, version and date.
- **Recover explicitly** — bad-generation rollback, pre-write backup, fallback to a trusted state; side effects that cannot be rolled back are not described as reversible.
- **Scope travels with the claim** — “internal validation”, “PC-evaluated”, “emulator”, “not production”, “not deployed” sit next to the number. Negative and retired numbers remain in the record.

The diagrams are original portfolio artwork or reorganised versions of the audited project diagrams; no external scripts, embedded fonts or private implementation. See [architecture/README.md](architecture/README.md).

## Evidence and performance: numbers, scope, and what did not work

The full tables and readable data are in [benchmarks/README.md](benchmarks/README.md) and [benchmarks/data/](benchmarks/data/README.md). These are the records that best show how I make engineering judgements.

### Model quality and its boundaries

| Item | Result | Boundary |
|---|---:|---|
| 25-class dishes · 4-member ensemble | **93.76% Top‑1** (2,511/2,678) | Internal validation; 4th member depends on a local cache; not general-world accuracy |
| On-device student v10 | **92.27% Top‑1 / 98.66% Top‑3** | Same 2,678 internal images, PC evaluation; device accuracy not measured |
| Whole-meal segmentation (49 images) | F1 **0.503** vs grid 0.364 | Small research sample; per-image paired p=0.0077; best ablation 0.532 not default; not production accuracy |
| Weight calibration (ECUSTFD) | Mean within-class MAPE **12.0%** | Only 18 classes with n≥4; cross-class 88–90%; serving still uses area share × assumed mass; not wired in |
| Synthetic stress set (270 images) | Top‑1 **64.81%** | Deliberately reported as a negative domain-shift signal, not a headline accuracy |
| TinyCNN board research | FP32 74.26%; PTQ simulation 74.44%; QAT 73.52% abandoned | Four coarse classes, PC simulation only; board not received, never flashed, never run |

### Performance work: what holds and what does not

| Experiment / change | Observation | Engineering judgement |
|---|---|---|
| **CPU thread count** (472 internal images, 15-class stack; one run per setting) | 4 threads mean **160.41 ms** / P95 218.74 ms; 24 threads mean **207.95 ms** / P95 239.74 ms; mean **22.9% lower**; load 10.46 s vs 8.03 s | A profiling lead for CPU oversubscription; **not a tuned production setting**; Top‑1 465/472 belongs to this internal set only |
| **Read CLIP weights once** (30-image CPU runs B/C) | Load 85.10 s → **65.52 s**; warm mean 258.47 → **272.89 ms** (slower); predictions identical sample-by-sample | Load time fell, but there is no evidence inference became faster; not advertised as a speed-up |
| **Pure CLIP encoder CPU vs CUDA** (15 images) | Warmed mean 69.33 ms → **5.65 ms**; first CUDA call 389.41 ms; cosine 0.999648 | Encoder-level comparison; excludes preprocessing, ensemble and HTTP; dispatch unchanged; not an end-to-end speed-up claim |
| **Local real HTTP baseline** (04R‑A, 5 scenarios, n=30 each) | Server mean 4.0–597.5 ms; P95 7.1–638.0 ms; cold start 16.42/16.17 s | CPU float32 shim, dish path 3/4 members, one image per scenario, single concurrency; not native or production performance |
| **True INT8 on-device attempt** | 4.35 MB quantised artifact; emulator **1/25**; FP32 restored 24/25 | Rejected and removed; no INT8 speed or accuracy-parity claim. This negative result matters more than “we compressed it to 4 MB” |

**Changes that actually entered the product path**: path-safe model delivery with raw-byte fidelity, bad-generation/blacklist rollback, explicit degraded states, account epoch and stale-response rejection, upload/decompression boundaries, log scrubbing — and refusing unverified optimisations. Full scope in [inference-performance.md](benchmarks/smartkitchen-inference-performance.md); tidy source data in [benchmarks/data/](benchmarks/data/README.md).

## Selected code

These are **independently written teaching samples**, not production source and not enough to reconstruct the complete systems. Five modules cover permissions, state, model delivery and protocol edges:

| Sample | Judgement it shows |
|---|---|
| [`model_delivery.py`](code-samples/smartkitchen/backend/model_delivery.py) | Strict name allowlist, resolved-path containment after symlink resolution, raw manifest bytes, size caps |
| [`recognizer_contract.py`](code-samples/smartkitchen/inference/recognizer_contract.py) | Typed inference contract, bounded confidence, explicit degraded state instead of silent defaults |
| [`request_guard.mjs`](code-samples/smartkitchen/client/request_guard.mjs) | Account/scope epoch and latest-request guard so stale responses cannot overwrite current UI |
| [`approval_policy.py`](code-samples/hanlin/approval_policy.py) | Explicit four-tier decision table; hard blocks before trusted/approved; approval distinct from preview/deny |
| [`openai_sse.py`](code-samples/hanlin/openai_sse.py) | OpenAI-style SSE wire format: deltas, tool arguments as a JSON string, terminal chunk and `[DONE]`; Unicode-safe |

```python
# From code-samples/hanlin/approval_policy.py: the ordering is the safety design.
if request.hard_block:
    return Decision.DENY
if request.kind is ActionKind.READ:
    return Decision.ALLOW
if tier is PermissionTier.READ_ONLY:
    return Decision.DENY
if tier is PermissionTier.PLAN:
    return Decision.PREVIEW
if tier is PermissionTier.ASK:
    return Decision.ALLOW if request.approved else Decision.ASK
```

Run every sample (Python 3.11+ / Node.js 18+; no network, model or API key):

```bash
python -B -m pytest code-samples/smartkitchen/backend/test_model_delivery.py \
  code-samples/smartkitchen/inference/test_recognizer_contract.py \
  code-samples/hanlin/test_approval_policy.py code-samples/hanlin/test_openai_sse.py -q
node --test code-samples/smartkitchen/client/request_guard.test.mjs
```

Current result: Python **58 passed, 1 skipped** (the skip is Windows refusing symlink creation); Node **6 passed**. Tests depend only on the standard library + pytest / Node's built-in runner. Per-sample boundaries and omissions are in [code-samples/README.md](code-samples/README.md).

## How I work

1. **Evidence before conclusions** — every number carries its dataset, hardware/environment, sample size, version and limits; negative results stay and retired numbers are not reused.  
2. **Boundaries are part of the design** — local-first defaults, approvals, rollback, least privilege, path containment, no credentials in repositories.  
3. **Define failure states first** — a recogniser may be unavailable, a model may be missing, a network may time out; the system must degrade explicitly rather than fake success.  
4. **Write for the next reader** — runnable samples, checkable CSVs, and clear statements of what was omitted; never claim a framework's or an AI assistant's capability as my own.  
5. **AI is a tool** — AI coding assistants were used for implementation and review; architecture choices, final integration and verification are my responsibility.

## Boundaries and non-claims

- This repository is a **portfolio**, not a complete source tree, runnable product, model weight release or data release; it does not provide a path to rebuild the full systems.  
- **No production SLA, retail-phone accuracy, real-phone latency, concurrent QPS, third-party independent reproduction or security certification** is claimed. HarmonyOS evidence comes from an API 24 x86_64 emulator.  
- Hanlin Console's tests come from a private, isolated audit copy; **the 187 tests cannot be re-run from this repository**. In the default environment: 185 passed / 1 failed / 1 skipped; the failure was an environment-specific hard-coded path, later fixed in an isolated portability patch. Remote CI is unverified.  
- There is no general autonomous planner, agent chatroom/swarm or parallel development; no OS sandbox. Image generation, IM bridge and step cache are experimental and outside the core claims.  
- The original projects have separate source/history clean-up and permission items; this repository contains only allowlisted, reviewed material.  
- Names and trademarks of third parties belong to their owners; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). This is an **all-rights-reserved** portfolio, not an open-source release; see [COPYRIGHT.md](COPYRIGHT.md).

## Contact

- Reach me through **GitHub Issues** on this repository or via [spike-faye-lei](https://github.com/spike-faye-lei). Issues are welcome for recruiting, project questions and technical discussion.  
- I do not publish a personal email here; we can arrange a private channel after initial contact on GitHub.  
- Open to roles in **AI application engineering / full-stack / edge AI / model evaluation and optimisation / multi-model systems engineering**.

<sub>© 2026 spike-faye-lei. Portfolio text, diagrams, video and code samples are original unless attributed. See [COPYRIGHT.md](COPYRIGHT.md). Last updated 2026-12-21. · github.com/spike-faye-lei/Engineering-Portfolio</sub>
