# SmartKitchen

**An AI kitchen and nutrition assistant for HarmonyOS NEXT** — an ArkTS client, FastAPI backend, on-device ncnn inference, and an evidence-first model-evaluation and release-engineering practice.

[简体中文](README.md) · [English](README_EN.md) · [Technical overview](docs/technical-overview.md) · [AI engineering](docs/ai-engineering.md) · [Edge–cloud design](docs/edge-cloud-design.md) · [Project status](docs/project-status.md) · [Security](SECURITY.md)

> **Portfolio edition.** This is a sanitized engineering case study for job applications, **not the product source repository**. Complete source code, model weights, training/evaluation data, core training/compression implementations, internal prompts and real user data are not included. Code under `code-samples/` is independently rewritten teaching material. Every figure carries its scope and limitation; snapshot date **2026-12-21**.
>
> **Critical boundaries:** all “on-device/device” evidence comes from a **HarmonyOS API 24 x86_64 emulator**, not a retail phone. The INT8 attempt failed and its assets were removed — **it is not deployed**. The MCU board was never received and **no hardware run exists**. OTA is experimental and default-off.

## 30-second overview

SmartKitchen explores the full loop of “photograph a meal, record it clearly”: recognise an ingredient or home-style dish → let the user confirm the label and portion → estimate nutrition → write a food record → review trends/reports, while keeping on-device recognition, recipes and cooking guidance usable without a network. It is a **local-first, degradable, verifiable** consumer health tool — not a demo claiming general-purpose recognition accuracy.

My work covers product definition, AI integration and evaluation, the FastAPI backend, the HarmonyOS NEXT client, testing and release engineering. The portfolio focuses on three things: **AI trade-offs under edge constraints**, **turning model metrics into credible evidence**, and **using negative results and explicit boundaries to protect users and the project**.

<table>
<tr>
<td align="center" width="20%"><img src="assets/screenshots/01-today.png" width="210" alt="Today home"><br><sub>Today · guest sample</sub></td>
<td align="center" width="20%"><img src="assets/screenshots/02-on-device-recognition.png" width="210" alt="On-device result"><br><sub>Recognise & confirm portion</sub></td>
<td align="center" width="20%"><img src="assets/screenshots/03-nutrition-history.png" width="210" alt="Nutrition history"><br><sub>History · synthetic records</sub></td>
<td align="center" width="20%"><img src="assets/screenshots/04-guided-cooking.png" width="210" alt="Recipe"><br><sub>Recipe & cooking entry</sub></td>
<td align="center" width="20%"><img src="assets/screenshots/05-cooking-timer.png" width="210" alt="Focus cooking"><br><sub>Focus mode · timer</sub></td>
</tr>
</table>

*Captured during **HarmonyOS API 24 x86_64 emulator** verification on 2026-12-20/21. Guest/built-in samples or a local temporary synthetic test account were used; this is not real personal health data. The synthetic account label in `03` is masked. These are not retail-phone screenshots and do not prove accuracy or production readiness. See [screenshot provenance](assets/screenshots/README.md).*

## System architecture

![SmartKitchen system architecture: client, FastAPI control plane, model services and research paths](assets/diagrams/system-architecture.svg)

- **Client**: HarmonyOS NEXT / ArkTS / ArkUI, 20 routes and a 5-tab information architecture; local state isolated by server + account with stale-response, offline-notice and demo-isolation handling; on-device ncnn FP32 inference after weight verification.
- **Backend**: Python 3.11 / FastAPI; JWT protects business endpoints; local SQLite state; 20+ API modules for recognition, meals, nutrition, history, reports, recipes, health records and model delivery; loopback by default, CORS off by default, generic 500 responses and scrubbed logs.
- **Model services**: a 4-member heterogeneous ensemble for 25-class home-style dishes on the server; a distilled MobileNetV3‑Large student running under ncnn FP32 on the client; whole-meal segmentation/weight calibration kept as research, not a production guarantee.
- **Research paths**: INT8, TinyCNN/QAT, edge–cloud cascade and RK2206/MQTT have code or research records but **did not enter production or hardware validation**; they are dashed in the diagram. Details: [docs/architecture.md](docs/architecture.md), [docs/ai-engineering.md](docs/ai-engineering.md).

## Actual status today

| Area | Status | Verified facts | Not verified / not claimed |
|---|---|---|---|
| HarmonyOS client | **Implemented, emulator-verified** | 20 routes, 5 tabs, recognition/nutrition/recipes/cooking/reports/settings; **206/206** ArkTS unit tests (2026-12-21); emulator UI and screenshot evidence | Real-phone camera, TTS, low-memory behaviour, real gallery and home widgets not certified; not published to an app store |
| Server recognition | **Implemented, internal validation** | 25-class dish 4-member ensemble **93.76% Top‑1 (2,511 / 2,678)** on the internal validation set via the serving path (2026-11-05/06) | Not general-world accuracy; the 4th member requires a local cache (isolated eval loaded 3/4); no population benchmark |
| Distillation / edge student | **Implemented, PC-verified + emulator-integrated** | v10 MobileNetV3‑Large student: **92.27% Top‑1 / 98.66% Top‑3** on the same 2,678 internal images with center preprocessing (PC); packaged in ncnn for the emulator | Device accuracy not measured; 24/25 demo set is not accuracy; training/distillation code and weights private |
| On-device ncnn | **FP32 implemented, emulator-verified** | 25 demo images **24/25**; UI average **80 ms** (includes first image, excludes first model load); async 100/100 sequential, 10/10 concurrent | x86_64 emulator, not a phone; no real-device latency/accuracy/thermal/low-memory claim |
| INT8 / PTQ / QAT | **Experimental; partly rejected** | dish25 true ncnn INT8 ≈ 4.35 MB PC artifact; emulator trial **1/25** → reverted FP32, assets removed; TinyCNN PTQ 74.44% (4 coarse classes, fake-quant simulation); QAT 73.52% abandoned | **INT8 is not deployed**; no board run; old QAT 75.83% belongs to old data and is not cited |
| Meal segmentation / weight | **Research, small sample** | 49 meal images: segmentation F1 **0.503** vs 3×3 grid 0.364 (per-image paired p=0.0077); mask-area vs annotated-area r=0.818 (segmentation-only) | Small sample, narrow label coverage; missing weights fall back to grid; ECUSTFD 12.0% is a within-class mean; **serving still uses area share × assumed total mass**, not calibrated weight |
| Model OTA | **Experimental, default off** | RSA‑2048 manifest signature, SHA‑256, generation directories, rollback/blacklist, path-safe delivery; emulator T1/T3–T7 evidence (T2 public hosting and the T5 cancel button were not separately verified) | Public HTTPS end-to-end incomplete; real-device install not certified; feature flag defaults off; not a shipped OTA |
| MCU board / MQTT | **Prototype, hardware unverified** | C firmware and MQTT/WebSocket bridge code exist; TinyCNN weights and export files exist | Board not received, never flashed, no serial/hardware test, no MQTT field integration; no “three-tier integration complete” claim |
| AI dietitian | **Implemented; online path needs re-verification** | Optional external LLM on the backend; offline knowledge/guidance fallback works and appears in UI verification | Latest QA did not call a paid reply; online timeout/context/quality not re-tested in December; not medical advice |
| Face login | **Code exists; not showcased here** | Member-management feature; historical security audits found liveness/frame issues | No latest end-to-end or real-device certification; not claimed “complete”; no biometric implementation in this portfolio |
| Automated tests | **Local pass, CI disabled** | Full backend tree **192 passed, 1 skipped** (missing UEC‑256 data); UI **206/206**; static gates for routes/model hashes/release hooks | Private repo Actions disabled; no remote-CI-green claim; no production SLA; tests do not replace device/online acceptance |

Full matrix and why retired figures are excluded: [docs/project-status.md](docs/project-status.md), [benchmarks/model-evaluation.md](benchmarks/model-evaluation.md).

## AI engineering: what we built — and what failed

### Multi-model ensemble inference

The 25-class dish line serves a four-member heterogeneous ensemble (CLIP-family heads, a DINOv2 probe and a fine-tuned head) and reaches **93.76% Top‑1** on the internal 2,678-image validation set. That is an internal result: the ensemble needs a local cache, an isolated run only loaded 3/4 members, and there is no population benchmark. The edge app ships a distilled student — not the full server ensemble.

### Distillation and lightweight deployment

The v10 student (MobileNetV3‑Large) distils a five-member teacher into an on-device ncnn model: **92.27% Top‑1 / 98.66% Top‑3** on the same 2,678 internal images with App-aligned center preprocessing (PC). The 24/25 emulator demo is end-to-end path evidence, **not** device accuracy. Distillation/training recipes, teacher logits, weights and data are not published.

### On-device inference: FP32 works; INT8 was tested and rejected

- The packaged app uses **FP32 ncnn + JS fallback**; INT8 is not enabled.
- A truly quantized dish25 INT8 artifact (≈ **4.35 MB**) produced **1/25** correct on a temporary emulator build, collapsing mostly to one class. It was reverted to FP32, removed from the package and retested at 24/25. **This negative result is kept deliberately**, because otherwise a fake-quant “100% agreement” figure could be misread as deployment.
- A separate board-target TinyCNN research line maps 15 classes into 4 coarse groups: PTQ fake-quant 74.44%; the board never arrived and the firmware never ran; QAT fell to 73.52% after data expansion and was abandoned. See [docs/ai-engineering.md](docs/ai-engineering.md).

### Whole-meal analysis: a research signal, not a product guarantee

On 49 meal images, instance segmentation raised set-level F1 from 0.364 (3×3 grid) to 0.503 (per-image paired p=0.0077) and cut false positives from 95 to 37; however, the sample is small, label coverage is narrow, recall gain is limited, and missing weights fall back to the grid. Weight calibration is similarly limited: 12.0% MAPE is a within-class average over 18 classes with n≥4; cross-class error is 88–90% and the calibrated method is not wired into serving.

### Model versioning and OTA: rollback first, launch later

Implemented so far: signed manifests, per-file SHA/size checks, class-count binding, generation directories, bad-generation rollback/blacklist and path-safe model delivery. Emulator evidence covers signature, download, install, rollback and a settings entry (T1 and T3–T7; public T2 and the T5 cancel-button path were not separately verified). Public HTTPS end-to-end is incomplete, real-device install is uncertified and the feature flag is OFF by default. OTA is therefore labelled **experimental**, not shipped.

## Performance and quality: the numbers and their scope

Full methods, hardware, P50/P95, cold/warm separation and failure attribution: [benchmarks/inference-performance.md](benchmarks/inference-performance.md), [model-evaluation.md](benchmarks/model-evaluation.md), [test-methodology.md](benchmarks/test-methodology.md).

| Evidence | Result | Scope (must stay attached) |
|---|---:|---|
| ArkTS unit tests | **206 / 206** | Local Hvigor, 2026-12-21; emulator project; not real-device E2E |
| Backend tests (full backend tree) | **192 passed + 1 skipped** | 2026-12-20, ~123 s; skip = missing UEC‑256 dataset; full test tree is not published here |
| Emulator demo set | **24 / 25**; UI avg **80 ms** | API 24 x86_64 emulator; 25 built-in demo images; FP32; first model load excluded; **not accuracy, not a phone** |
| 25-class dish · server 4 members | **93.76% Top‑1** (2,511 / 2,678) | Internal validation set; 2026-11-05/06; v7 needs a local cache; not general accuracy; retired 2,676-subset 93.80% |
| 25-class dish · student v10 | **92.27% Top‑1 / 98.66% Top‑3** | Same 2,678 internal images; PC, center preprocessing; device not measured |
| 15-class ingredient · 472-image CPU run | **465 / 472** Top‑1; 4 threads mean **160.41 ms**, P95 **218.74 ms** | Internal image-library set, single run, decode included, no HTTP, training overlap possible; not generalizable |
| Real HTTP backend (single concurrency) | 5 scenarios, server mean **4.0–597.5 ms**; cold start 16.17–16.42 s | 04R-A isolated environment; CPU float32 shim; dish 3/4 members; one image × 30 hot requests; not native or concurrent |
| Same CLIP encoder | CPU 69.33 ms vs CUDA 5.65 ms warm mean | RTX 4060 Laptop; 15 images; encoder only, preprocessing excluded; production dispatch unchanged |
| INT8 dish attempt | **1 / 25** → rejected | Temporary emulator build; FP32 restored; not deployed |

> Most of these are **single-run, small-sample, internal-set, emulator or local-hardware** results. They establish what happened under a defined protocol, not generalisation or a production SLA. In one sentence: **“I can measure a number properly and state clearly what it does not prove.”**

## Hard problems and trade-offs

1. **Offline experience vs trustworthy records.** On-device recognition works without a backend, but “recognised” is not “recorded”. The user confirms label/portion first; recording goes through the configured server; offline states are explicit, not fake-success.
2. **Stale state across account/server changes.** Async recognition and local writes can race. Scope keys (server + account), request epochs/tickets, late-response rejection, account-scoped storage and receipt-bound undo reduce the risk of old-identity data overwriting the current UI.
3. **Footprint, memory and latency.** The server uses a heterogeneous ensemble for internal accuracy; the client uses a distilled student for deployability; INT8 was rejected on real emulator evidence. A faster CUDA encoder does not become a “system-wide speed-up” claim; production inference remains CPU/FP32-baseline in the recorded evidence.
4. **Evidence before conclusions.** The project maintains an authoritative-numbers table and retires old figures: pre-clean 92.50/94.26/90.56, subset 93.80, old QAT 75.83, the 12.0% weight MAPE, etc. Error cases and failed experiments are retained.
5. **Safe API defaults.** Loopback binding, JWT on business APIs, generic error responses, log scrubbing, upload size/pixel/format/decompression-bomb checks, strict model-delivery path containment and OTA verification/rollback. These are not a compliance certification, but show engineering care for failure paths.

## My role

Sole developer/maintainer (personal graduation project): product and interaction definition, backend/client integration, model evaluation and integration, edge deployment, performance/test/release evidence, documentation and risk boundaries. AI coding and review assistants were used during development; **adoption, integration and final verification remained my responsibility**. I do not present AI-tool or third-party capabilities as team experience or unverified modules as completed.

## Repository map

- [docs/technical-overview.md](docs/technical-overview.md) — stack, module map and key design choices
- [docs/architecture.md](docs/architecture.md) — components, trust boundaries and data flow
- [docs/ai-engineering.md](docs/ai-engineering.md) — real status of ensemble, distillation, edge, segmentation, quantisation and OTA
- [docs/edge-cloud-design.md](docs/edge-cloud-design.md) — edge/cloud paths, offline boundaries and non-shipped research
- [docs/engineering-workflow.md](docs/engineering-workflow.md) — AI-assisted development, verification discipline and review cases
- [docs/project-status.md](docs/project-status.md) — completed, experimental, retired and unverified matrix
- [benchmarks/inference-performance.md](benchmarks/inference-performance.md) · [model-evaluation.md](benchmarks/model-evaluation.md) · [test-methodology.md](benchmarks/test-methodology.md)
- [assets/diagrams/ai-model-decisions.svg](assets/diagrams/ai-model-decisions.svg) — model decisions and what is not deployed
- [code-samples/README.md](code-samples/README.md) — three whitelisted teaching samples and how to run them
- [COPYRIGHT.md](COPYRIGHT.md) · [SECURITY.md](SECURITY.md) · [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)

## Explicit non-claims

- No general real-world accuracy, industry leadership or “100% accuracy”; all precision is scoped to internal/research sets.
- No claim that emulator evidence is real-phone or MCU-board evidence; no claim that TinyCNN fake-quant is firmware execution.
- No claim that INT8, QAT, edge–cloud cascade, MCU board, MQTT, public OTA or face login is deployed/accepted.
- No production-readiness, medical-advice, compliance or online-stability claim. This repository is not a complete system or a reproduction licence.
- Old 92.50 / 94.26 / 90.56 / 92.69 / 90.83 / 75.83 figures are **not** current metrics; they were cleaned, revised or retired.

## Licence and use

This showcase repository is an **all-rights-reserved** portfolio artifact and grants no MIT/Apache/GPL licence; see [COPYRIGHT.md](COPYRIGHT.md). According to the original licence files at audit time, the client code was MIT-licensed and the backend/training code was CC BY-NC 4.0 (the original rights files govern); third-party components and datasets are attributed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). No original source, weights, data or thesis material is bulk-copied here. See [SECURITY.md](SECURITY.md) for private reporting.
