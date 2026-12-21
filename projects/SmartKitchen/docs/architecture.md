# Architecture / 系统架构

> **Portfolio view.** This is a sanitized architecture description of the real SmartKitchen system at the 2026-12-21 evidence snapshot. It omits internal service addresses, deployment topology, model weights, training recipes, checkpoints, complete data schemas and security rule details. See [system-architecture.svg](../assets/diagrams/system-architecture.svg) for the one-page view and [project-status.md](project-status.md) for what each part actually verifies.

## 1. Design context

SmartKitchen is a **local-first nutrition and kitchen assistant** for HarmonyOS NEXT. The intended loop is:

```text
photo / manual entry
     ↓
recognise ingredient or dish (edge or server)
     ↓
user confirms label & portion
     ↓
nutrition estimate → food record → daily summaries / trends / reports
     ↘ recipes, guided cooking, optional AI dietitian
```

The architecture prioritises four qualities:

1. **Usable when offline**: the client can run the on-device recognition path; backend-dependent actions fail with explicit states rather than fake success.
2. **User-confirmed records**: recognition is a suggestion; the record is written only after the user confirms label and portion, and only when the required backend is configured.
3. **Verifiable releases**: strict local test gates, evidence notes, model manifests with hashes and pre-release checks; no unreviewed automation.
4. **Local privacy defaults**: loopback-only backend, JWT on business endpoints, CORS off by default, explicit HTTPS requirement for external connections, scoped local data.

It is **not** a distributed, multi-tenant production service. There is no production deployment, scale-out topology or service SLA in this portfolio.

## 2. Component map

### 2.1 HarmonyOS NEXT client (ArkTS / ArkUI)

- **Platform**: HarmonyOS NEXT / ArkUI Stage model; 20 routes grouped into a 5-tab IA (Today, Nutrition, Recipes, Assistant, Me).
- **Recognition entry**: camera/gallery/sample image or real-time mode; user explicitly triggers online recognition. The current UI does not silently upload a photo.
- **On-device inference**: ncnn runtime bound through the native layer, with FP32 model assets and hash verification before use; a JS fallback path remains for unavailable native inference. **INT8 is not enabled.**
- **State & data**: local stores are scoped by server + account; request epochs/sequence guards discard late responses; snapshots and safe JSON stores handle corruption; photos have explicit lifecycle/cleanup; demo mode is read-only and isolated from real records.
- **Network**: base-URL normalisation and same-origin token injection; redirects disabled and proxy disabled for auth-bearing requests; public cleartext HTTP rejected except controlled LAN debugging with user confirmation; HTTPS uses system CA in release.
- **Model updater**: experimental, default-off. It verifies a signed manifest and file hashes, stages downloads, keeps at most active/previous generations, rolls back on a bad generation and blacklists failed generations for a limited period. Releases keep test hooks off.

**Not verified:** retail-phone camera pipeline, real TTS, low-memory behaviour, real-device accuracy/latency, home widget, app-store release.

### 2.2 FastAPI backend (local-first control plane)

- **Runtime**: Python 3.11, FastAPI/Uvicorn, SQLite; runs on loopback by default. Desktop/dev use is local; no production container/Kubernetes topology is claimed.
- **Entry & middleware**: JWT on protected APIs, login rate limiting, upload validation, CORS off unless explicitly configured, global error handler returning a generic 500 body while logging details, and a log scrubbing layer. Model manifest/file endpoints are intentionally unauthenticated: the manifest is signed and model files carry signed hashes; downloads carry no user identity.
- **API domains**: authentication/members, recognition (ingredient, dish, apple variety, subtypes), meal analysis (segmentation/grid), nutrition, history, health records/reports, recipes/guidelines, plates, chat/AI dietitian, settings, feedback, image generation, board/MQTT, and model manifest/files.
- **Request offloading**: CPU model calls use a thread pool; external LLM calls use async/thread offload. This is per-request offloading, **not** a durable job queue or task system.
- **Persistence**: SQLite holds users, members, records, preferences, face-auth metadata where enabled and other local state. A fresh database is initialised on first run; no real user database is distributed here.
- **Failure handling**: missing model/face dependencies degrade to explicit 503 responses; missing segmentation weights fall back to grid analysis; corrupted/missing data files are surfaced in health status; global unhandled exceptions return `internal error` and are logged with scrubbed details.

### 2.3 Model layer

- **Server dish recognition (25 classes)**: 4-member heterogeneous ensemble, CLIP-family heads + DINOv2 probe + fine-tuned heads. A member that needs a local CLIP JIT cache is skipped if absent (potentially 3/4 members). Headline internal validation: **93.76% Top‑1 (2,511/2,678)**; see [model-evaluation.md](../benchmarks/model-evaluation.md).
- **On-device dish student (25 classes)**: distilled MobileNetV3‑Large v10, PC internal validation **92.27% Top‑1** (center preprocessing) and packaged as FP32 ncnn.
- **Ingredient research stack (15 classes)**: earlier CLIP zero-shot/MobileNet/DINOv2 experiments and distillation; historical, not the current headline (see retired figures).
- **Whole-meal analysis**: optional YOLO11-family segmentation path with per-instance classifier and area-share weight estimate; falls back to 3×3 grid. Research F1 0.503 on 49 images; not a production accuracy claim.
- **Optional AI dietitian**: external LLM call (operator-configured key); offline knowledge/guidance fallback; verified only in offline-fallback UI tests recently.
- **MCU/TinyCNN path**: separate 4-class coarse classifier research for a board target; PTQ fake-quant result only; no board execution.

The public portfolio does not include the models, weights, training pipelines, label maps, teacher logits, compression/QAT code, prompts or data.

### 2.4 Optional integrations

- **MQTT board bridge**: backend subscribes to board MQTT messages and pushes over WebSocket when `MQTT_HOST` is configured; a C firmware prototype exists. The board was never received; no hardware/MQTT field validation.
- **Model OTA**: backend serves signed manifest bytes and artifact files; client updater is experimental/default-off (task detail in [ai-engineering.md](ai-engineering.md)).
- **External AI provider**: only used when the operator configures a key; stored encrypted at rest in the private backend design; not included or configured in this portfolio.

## 3. Trust and data-flow boundaries

| Boundary | Default | Controls | Limits |
|---|---|---|---|
| Client ↔ backend | Backend loopback `127.0.0.1`; client must be configured with a base URL | HTTPS required for non-local endpoints; same-origin token injection; no redirects/proxies; JWT on protected APIs | No built-in TLS termination; production needs a reviewed reverse proxy; LAN cleartext is explicitly a local-debug mode |
| Client ↔ internet/cloud LLM | Disabled until configured | User enters a server/base URL and optional provider key; HTTPS policy; release CA | Third-party provider retention/terms are outside the project's control; online AI path not re-verified recently |
| Backend ↔ model files | Local data directory | Filename allowlists, resolved path containment, manifest bytes returned verbatim, SHA/size verification by client, signed manifest | Compromised backend host would still have local file access; model artifacts are not DRM |
| Backend ↔ user data | Local SQLite and upload temp files | JWT; per-user filtering in APIs; upload limits; no real DB in repo; scoped storage; face/key protections in the private implementation | Not a certified PII/health-data compliance system; data-retention/consent/backup policy requires separate review |
| OTA client ↔ model server | Default off; HTTPS required | RSA signature over canonical manifest, SHA-256/size/class count checks, generation rollback, bad-generation blacklist, path constraints | Public HTTPS end-to-end not completed; real-device install and memory peak not certified |
| Board ↔ backend | Disabled unless MQTT host configured | Local MQTT/WebSocket path; board message push | No user binding on board data; no hardware validation; device configuration is outside this portfolio |

## 4. Key flows

### 4.1 Explicit offline recognition

```text
user chooses sample/photo
  → client confirms image + mode
  → on-device ncnn (FP32) → label + confidence
  → user reviews label / weight / portion
  → if offline: status explains recording needs a configured server; no fake write
  → if online: authenticated request writes the confirmed record
```

The offline path is **explicit**, not an automatic hidden fallback behind every online request. The latest UI labels off-device/offline state (e.g. “端侧离线识别”) and offers a server-setting entry.

### 4.2 Online recognition & record

```text
photo or JSON/base64 → validation (size/pixels/decoding)
  → JWT identity
  → model path (ensemble / meal segmentation or grid)
  → normalized label + confidence (and nutrition estimate)
  → user confirms portion → record API → SQLite
  → history / daily summary / report / leaderboard
```

`run_in_threadpool` keeps CPU inference off the event loop. No durable task queue exists; requests are bounded in-process.

### 4.3 Model delivery / OTA (experimental)

```text
backend serves: manifest bytes verbatim + artifacts (strict allowlist, path containment)
client: verify RSA signature over canonical manifest
        → verify size/SHA-256/class count
        → stage download → activate generation
        → on failure rollback to previous/built-in + blacklist; keep active/previous only
```

T1 and T3–T7 emulator checks passed (signature, download, install, rollback, settings entry, release obfuscation-field checks). T2 public hosting and the T5 cancel-button path were not separately verified; public HTTPS E2E and real-device install are not complete. The feature flag defaults to off, and no production OTA claim is made.

### 4.4 Optional AI dietitian

Backend loads recent records and the question, calls an external LLM if configured, and enforces timeout/error handling. Without a key or connectivity, the client uses an offline knowledge/guidance path and clearly distinguishes it from personalised online advice. **The latest verification exercised the offline fallback, not a paid online response.**

## 5. Reliability and security properties (and limits)

- **Explicit failure**: missing model → 503; missing segmentation weights → grid fallback; unhealthy data files → surfaced by health; network failure → offline notice; no silent status-code leakage.
- **State integrity**: scoped storage, epoch/sequence guards, safe snapshots, receipt-bound undo, pagination limits and demo mutation guards reduce client-state corruption; tests and emulator QA cover many of these paths.
- **Data protections**: JWT, per-user filtering, rate limits, upload constraints, secret encryption in the private design, log redaction, default loopback; see [SECURITY.md](../SECURITY.md).
- **Limits**: no multi-worker concurrency design, no distributed queue, no production load test, no formal threat model/compliance audit, no real-phone security review. The original source is outside this allowlist and would require a separate source-hygiene cleanup before any original-release decision; this portfolio does not redistribute it.

## 6. Explicit architecture non-goals

- Production high availability, horizontal scaling, multi-region deployment, SLOs.
- General-purpose medical diagnosis or treatment advice.
- Full image-recognition coverage of arbitrary foods; current published tasks are a 25-class dish set and research sets.
- Silent cloud processing; no automatic upload of photos to a backend/LLM.
- Hardware/MQTT “three-tier synergy” as a completed claim: board not integrated.
