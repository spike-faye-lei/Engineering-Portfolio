# Technical Overview / 技术总览

> A guided map of the engineering behind SmartKitchen: what technologies were used, which design decisions matter, and where to inspect the evidence. This is a sanitized portfolio; the full system, model weights, data, training code and internal prompts are private.

## 1. At a glance

| Dimension | Choice / fact |
|---|---|
| Product surface | HarmonyOS NEXT native app (ArkTS / ArkUI), 20 routes, 5-tab IA; onboarding through recognition, nutrition, recipes, assistant, profile |
| Backend | Python 3.11, FastAPI, SQLite, JWT, Uvicorn; local-first; 20+ API modules |
| Server vision stack | CLIP-family backbones, DINOv2 probe, fine-tuned heads; 4-member dish ensemble; 25-class Chinese home-style dish line; 15-class ingredient research line |
| On-device stack | ncnn via native/NAPI bindings; FP32 dish student (MobileNetV3‑Large distilled v10) + JS fallback; model hash checks |
| Whole-meal research | YOLO11-family segmentation, grid fallback, area-share portion estimate; ECUSTFD calibration study; not production accuracy/weight claims |
| Optional services | External AI dietitian (LLM), MQTT/WebSocket board bridge, ComfyUI image generation — all optional and bounded |
| Testing | 206/206 ArkTS unit tests; 192 passed + 1 skipped backend tests in the full local tree; static gates for routes/model hashes/release hooks/UI safety; emulator QA |
| Deployment posture | Local `127.0.0.1` backend by default; HTTPS expected via reverse proxy for external endpoints; no production deployment or app-store release claimed |

## 2. Technology stack and why

| Layer | Technology | Why it was chosen | Trade-off / limit |
|---|---|---|---|
| Client UI | ArkTS + ArkUI (Stage model) | Native HarmonyOS NEXT UX, system camera/files/permissions, local preferences, accessibility | Only HarmonyOS; real-phone hardware verification incomplete |
| On-device inference | ncnn + NAPI | Small footprint, CPU-friendly, offline capability on a phone/emulator without cloud dependency | Native build chain is complex; non-INT8 default; x86_64 emulator library setup differs from arm64 |
| Server API | FastAPI + Pydantic + Uvicorn | Typed request models, async endpoints, auto docs for development; threaded CPU offload | Single-process SQLite; no production multi-worker or durable queue design |
| Auth | JWT (HS256), PBKDF2 password hashing, token version revocation, rate limit | Simple local auth with logout/revocation semantics | No refresh token/device management; production hardening not claimed |
| Persistence | SQLite | Zero-operations local store; portable for a single-user/dev app | Not a multi-writer production database; migrations require care |
| Server models | PyTorch/torchvision, CLIP, DINOv2, classifier heads | High-quality frozen backbones + small trainable heads; reproducibility | Large dependencies/weights private; ensemble needs local caches; no external population benchmark |
| Distillation / edge | MobileNetV3‑Large v10 student, ncnn packaging | Reduces footprint while retaining acceptable internal accuracy; offline path | PC 92.27% is not device accuracy; device accuracy not paired; weights private |
| Whole-meal research | YOLO11-family segmentation, grid fallback | Instance-level ingredient localisation research; fallback keeps product usable | 49-image study; small sample; weight calibration not in serving |
| Optional AI | OpenAI-compatible/DeepSeek chat provider | Personalised nutrition guidance beyond rules | Online path not re-verified; not medical advice; external data terms apply |
| Quality gates | pytest, Hvigor unit tests, Node/Python static checks, evidence docs | Catch contract/state/security regressions locally | Private Actions disabled; some checks are static; no production CI/CD |

## 3. Module map (conceptual)

```text
HarmonyOS client
  ├─ pages / components        UI routes, guided cooking, history, reports, settings, model lab
  ├─ state & storage           scoped stores, snapshots, request guards, photo lifecycle, demo isolation
  ├─ networking                URL validation, HTTP transport, auth headers, OTA verification
  └─ native inference          ncnn bridge, weight hash checks, JS fallback

FastAPI backend
  ├─ auth / members            accounts, family members, access control
  ├─ recognize / dish / meal   image classification/ensemble, segmentation + grid, nutrition estimate
  ├─ nutrition / history       logs, summaries, trends, reports, rankings
  ├─ recipes / guidelines      recipe data and cooking guidance
  ├─ chat / settings           optional AI dietitian, user preferences
  ├─ models                    signed manifest + safe artifact delivery for OTA
  ├─ board / imagegen          optional MQTT bridge + image generation (not core)
  └─ security / database       upload validation, JWT, logging scrub, storage and migrations

Model / evidence layer (private)
  ├─ datasets & label maps      not distributed
  ├─ training/distillation      not distributed
  ├─ model weights              not distributed
  ├─ evaluation reports/logs    selectively summarised in benchmarks/
  └─ research scripts/records   not distributed
```

## 4. Engineering decisions worth discussing

### 4.1 “Recognise” is not “record”

The app deliberately separates inference from the act of persisting a meal. A prediction is shown with confidence and a chance to edit weight/portion; the user confirms before a record is created. Offline recognition is useful by itself, but the UI explains that writing a record needs a configured backend rather than queuing a false success.

**Why it matters:** health/nutrition records are user data, not telemetry. Silent or over-eager writes erode trust and produce bad downstream summaries.

### 4.2 State is scoped by identity, not just by page

Server/account changes can invalidate in-flight recognition and history requests. Client code uses account/server scope keys, request epochs/sequence checks, late-response rejection and scoped persistence. This was driven by real defects found during review (stale response overwrites, history/pagination mismatch, demo data leaking into real records).

**Why it matters:** mobile UIs are asynchronous and long-lived; guarding stale results is the difference between an occasional “wrong meal” and a data-integrity bug.

### 4.3 Verify the whole path, report every layer separately

The project's December measurements separate:

- pure CLIP encoder time (CPU vs CUDA);
- local ensemble inference including file open, decode and preprocessing;
- real HTTP backend requests at client and server, with further decode/preprocess/forward/post-process breakdown;
- cold start / first request / hot P50/P95;
- emulator UI average (hardware/device path) versus PC validation.

**Why it matters:** mixing these is the most common way AI demos inflate performance claims. The numbers are small-sample and mostly single-run, but their **scope is explicit** — see [inference-performance.md](../benchmarks/inference-performance.md).

### 4.4 Quantisation is an experiment, not a checkbox

INT8 is often presented as a guaranteed win. Here, the actual quantized dish artifact failed on the emulator (1/25 correct, collapse), while fake-quant simulation had looked favourable. The project reverted to FP32, removed the assets and preserved the negative result. TinyCNN PTQ/QAT is a separate coarse board model; its 74.44% simulation number is not a firmware result and the board never arrived.

**Why it matters:** running the artifact on the target path matters more than quoting a calibration report.

### 4.5 Model delivery as a security boundary

The model delivery endpoint treats `version` and `name` as untrusted: strict allowlists plus resolved-path containment reject traversal/symlink escapes; the manifest is returned byte-for-byte so the client's signature/SHA scope cannot drift. OTA adds a signed manifest, content hashes, generation directories, rollback and a default-off flag.

**Why it matters:** model updates are executable logic. A model download path must be treated with the same care as a software update channel.

### 4.6 Tests as evidence, not decoration

The project's full local test tree contains backend contract/security tests (192 passed, 1 skipped due to a missing dataset) and 206 client tests. Several checks are pure functions/static gates (route consistency, model hashes, release hooks). The project also recorded a failed run when the dataset root was not set (9 failed/1 error), then corrected the environment rather than weakening assertions.

**Why it matters:** a test count only means something with its tree, environment and skipped reasons. See [test-methodology.md](../benchmarks/test-methodology.md).

## 5. Selected code samples in this repository

These are **not** production code or an extract of the full backend/client. See [code-samples/README.md](../code-samples/README.md).

| Sample | Engineering pattern | Deliberately excluded |
|---|---|---|
| `code-samples/backend/model_delivery.py` + tests | Allowlist + resolved-path containment + byte-exact manifest + streaming SHA-256 | Router wiring, signing keys, real manifest/model metadata |
| `code-samples/inference/recognizer_contract.py` + tests | Typed result, confidence boundary validation, explicit unavailable/degraded fallback | Models, ensembles, preprocessing, thresholds, training/compression |
| `code-samples/client/request_guard.mjs` + tests | Scope/epoch invalidation and latest-request guard for async UI state | ArkTS implementation, token/storage schema, API/UI code |

The tests run with only Python 3.11/pytest and Node 18+; see the test results in [test-methodology.md](../benchmarks/test-methodology.md).

## 6. What is intentionally absent

- Model weights, teacher logits, feature caches, training/distillation/quantisation pipelines and label maps.
- Raw datasets and images; private annotations; user databases; real health records; face embeddings.
- Internal prompts and the full internal agent/automation setup.
- Full backend/client source, credentials, signing/OTA keys and device configuration.
- Thesis/defence/application materials, school/advisor/personal information.
- Reproduction code sufficient to rebuild the complete commercial/graduation system.

The portfolio is designed to show **how the engineer thinks and verifies**, not to hand over the product.
