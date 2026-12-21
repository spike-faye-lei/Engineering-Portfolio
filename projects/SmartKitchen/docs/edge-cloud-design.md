# Edge–Cloud Design / 端云协同设计

> **Status framing:** SmartKitchen has an **explicit local-first edge path** and an **optional local/cloud backend**; it does **not** have an automatic production edge–cloud cascade or a completed MCU-board integration. This document separates what exists, what is research, and what is not claimed.

## 1. What “edge–cloud” means in this project

| Path | Where computation happens | What the user gets | Evidence level |
|---|---|---|---|
| **Offline edge recognition** | HarmonyOS client → native ncnn (FP32 dish student) + JS fallback | Label/confidence and portion confirmation without a backend | Verified on **x86_64 API 24 emulator** (24/25 demo set; 80 ms UI avg); not real phone |
| **Online recognition / records** | Client → explicit HTTPS (or controlled local HTTP debug) → FastAPI → model services → SQLite | Server ensemble recognition, meal analysis, saved records, history, reports, recipes, account/member features | Locally implemented and tested; real HTTPS deployment and online provider path not certified |
| **Optional AI dietitian** | Backend → operator-configured external LLM | Personalised nutrition Q&A using recent records | Offline fallback verified in latest UI QA; paid/online reply not re-verified |
| **Research cascade** | Offline analysis: small gate → cloud refinement | Simulated accuracy/load trade-off, not a product feature | Offline only; **no production routing code** |
| **Board + MQTT** | RK2206 target + board firmware + backend MQTT/WebSocket bridge | Prototype sensor/board integration idea | Hardware absent; never flashed; no MQTT field test |
| **Model OTA** | Backend model manifest/files → client updater | Signed, hash-checked model update with rollback | Emulator T1 and T3–T7 only (T2 hosting/T5 cancel gaps); public HTTPS E2E incomplete; default off |

The current architecture is therefore better described as **“local-first with explicit online modes”**, not a transparent edge–cloud continuum.

## 2. Product rules that keep the boundary honest

### 2.1 No silent photo upload

In the current UI, online recognition is user-initiated: the user picks/takes an image, chooses a mode, and triggers the operation. The client displays offline state clearly (e.g. “端侧离线识别 …”) and offers a settings entry when a backend is needed. Switching modes reuses the selected photo but does not automatically submit it. This is a privacy and user-expectation boundary, not just an optimisation detail.

### 2.2 Recognition output is a proposal, not a record

After recognition, the user sees label, confidence, portion/weight controls and a nutrition view. A record is written only after confirmation, and only when a backend is configured. In demo mode, writes are blocked and records are read-only. If the server is unavailable, the client uses offline notices; it does not pretend that an offline recognition was persisted.

### 2.3 No automatic offline-to-cloud fallback today

An automatic cascade would need calibrated confidence/abstention on the **actual** device path (not only PC), plus accounting for cost, latency, network and privacy. The project only studied this offline. In production code there is no automatic TinyCNN→cloud routing gate. The client/backend paths are explicit; a failed online call does not silently upload to a cloud LLM or another service.

### 2.4 State follows identity and endpoint

Local storage and cache keys are scoped by server + account; changing server/account invalidates in-flight results and clears or isolates previous state. The UI distinguishes local demo data from account data (read-only demo isolation). Receipt/history requests guard against stale results after account switching. This avoids the common edge-cloud bug where an old identity's response lands in a new identity's screen.

## 3. Why the offline path matters

- **Useful without connectivity:** recognition remains available if the backend is unreachable or intentionally not configured.
- **Lower data exposure:** an offline recognition does not send the photo anywhere. The user can inspect and correct the result before any network-backed recording.
- **Deterministic failure:** no silent error or empty result; the client surfaces offline conditions, validates API payloads, and uses safe default/offline states.
- **Offline-first product experience:** recipes and guided cooking are usable without a backend; the guided-cooking focus mode supports steps, timers and a dark treatment; TTS is not claimed as real-device validated.

## 4. Why the server path still exists

- **Accuracy is higher on the 25-class task in the internal evaluation:** the 4-member server ensemble reaches **93.76%** vs **92.27%** for the PC-evaluated student (both internal, different serving setups; not a universal comparison).
- **Larger models / more tools:** server can run segmentation, grid fallback, complex nutrition/personalised logic and optional external LLM calls.
- **Stateful features:** accounts, members, history, reports, leaderboards, recipes, model delivery and MQTT board bridge need a backend.
- **Operational flexibility:** model updates can be distributed with a signed manifest and rollback; edge packages remain smaller.

## 5. Costs and constraints of the current design

| Constraint | Consequence | Mitigation / status |
|---|---|---|
| Phone/emulator compute | Large models are impractical on-device; INT8 failed its emulator trial | Distilled student FP32; ensemble stays server-side |
| Backend is local/loopback by default | Client must be configured with a reachable URL; LAN/HTTPS needed for real use | URL validation and HTTPS policy; documented reverse-proxy approach; no production topology claimed |
| No automatic TLS termination in the backend | LAN cleartext only for controlled debugging; public use needs a reverse proxy | Documented; not verified as a live deployment |
| Real-device validity | All edge results are emulator or PC; phone hardware may differ | Explicitly marked unverified; no real-device claim |
| Model delivery complexity | Signing, rollback, cache and release obfuscation interplay | T1 and T3–T7 emulator evidence; T2/T5, public and real-device gaps remain |
| Research cascade does not transfer automatically | Offline gate result 91.11%@55.7% is not a product number | Kept as research; no routing gate in production |
| Board/MQTT unvalidated | Board data has no per-user binding; hardware may fail | Not claimed as working; board not received |

## 6. Research path: what the cascade study actually showed

An offline analysis evaluated a TinyCNN 4-class gate as a first-stage router for a 15-class server model on an internal 1,080-image validation set:

| Policy | Accuracy | Cloud load / notes |
|---|---:|---|
| Pure cloud | 92.50% | Baseline |
| Always route by predicted top‑1 | 73.06% | Candidate space reduced ~74%; accuracy loss too high |
| Route by top‑2 | 85.93% | Candidate space reduced ~48% |
| Confidence gate (e.g. τ=0.9) | 91.11% | **55.7% escalation rate** to cloud |
| τ=1.0 (always cloud) | 92.50% | 100% escalation |

This is a **trade-off curve**, not a free accuracy improvement. The result is on old 15-class internal data and was never re-tested in production or on-device. It also depends on a gate threshold and a 4-class coarse model that has never run on the board. We therefore present it as an experiment about **when** offloading is worth it, not as a deployed feature.

## 7. What is not claimed / what to finish next

1. **No automatic edge–cloud cascade in production.** If it is desired, first get real-device accuracy/confidence calibration, define privacy consent for any upload, and measure cost/latency under realistic network conditions.
2. **No real-phone or board validation.** Real-device latency/accuracy, camera, TTS, low-memory, board flashing and MQTT field latency remain open.
3. **No public OTA service.** Public HTTPS E2E, real-device install, download memory peaks and proxy deployment are incomplete.
4. **No “three-tier integration” claim.** Code and documents exist for the board path; hardware does not.
5. **No silent cloud AI.** A configured external provider may receive records when the AI dietitian is used; the latest evidence only verifies offline guidance. A privacy review is required before any real deployment.

## 8. How this showcases edge-AI engineering

Despite the gaps, the architecture demonstrates:

- choosing an **explicit offline path** with a real native runtime and measured constraints;
- keeping **server and device claims separate** (PC 92.27% vs emulator 24/25 vs server 93.76%);
- testing quantisation on the target path and **rejecting a bad artifact**;
- designing a **signed, rollback-capable** update path rather than an insecure download;
- treating identity, scope and user confirmation as first-class parts of an edge–cloud product;
- keeping a clear line between **research questions** (cascade, DAWE, calibration) and **what users actually get**.
