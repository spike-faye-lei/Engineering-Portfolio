# Project Status / 项目状态与完成度

> **Snapshot date:** 2026-12-21. The source project was under active development across several local worktrees and private branches; this portfolio is a **curated, independent case study**, not a release tag of the whole product and not an indication that every local change has been merged or published. All claims below come from local evidence reviewed for this snapshot; the evidence archive, weights and full source stay private.

## 1. Status vocabulary

| Label | Meaning |
|---|---|
| **Implemented & verified** | Functional code exists and was exercised by local tests and/or emulator evidence. The stated environment is part of the claim. |
| **Implemented, limited verification** | Code exists and some paths are tested, but key boundaries (real phone, online provider, GPU, etc.) are not verified. |
| **Research / experimental** | Offline study, default-off feature or an assay not integrated into production; may be small-sample. |
| **Rejected / retired** | Tried and rejected, or superseded; kept only as a negative result or historical note. |
| **Not claimed / not verified** | No sufficient evidence for a public statement. |

## 2. Capability matrix

| Capability | Status | What is verified | Boundary / what is not claimed |
|---|---|---|---|
| HarmonyOS NEXT client (ArkTS / ArkUI) | **Implemented & verified on emulator** | 20 routes, 5-tab IA; 206/206 ArkTS unit tests (2026-12-21); emulator UI flows and screenshots; account/scope guards, demo isolation, offline notices | Real phone camera/TTS/low memory/home widget not certified; no app-store release; a new homepage iteration was being verified but lacked final screenshots, so not used here |
| Account-scoped client state / stale-response guards | **Implemented & verified (tests + emulator)** | 206 tests include scope/epoch, guards, snapshots, safe JSON stores; evidence of history/record/undo fixes; synthetic-account QA | Does not imply production-grade multi-device sync or server authorization by itself |
| FastAPI backend & REST API | **Implemented & verified locally** | 20+ API modules; recognition, meals, nutrition, history, recipes, health, reports, chat, model delivery; local test tree 192 passed + 1 skipped | Full backend test tree is not in this portfolio; production deployment, concurrency, multi-worker and remote CI not verified |
| JWT auth & input/security controls | **Implemented, tested in backend tree** | PBKDF2 password hashing, JWT with version revocation, login rate limiting, upload limits/format checks, log scrubbing, default loopback, CORS off by default, path containment, model manifest bytes; 192-test backend tree | Not a security certification; no production auth/refresh-token/multi-device management; private tree hygiene issues remain to clean before publication |
| Ingredient recognition (15-class line) | **Historical research line** | Earlier ensemble/distillation experiments, including a 2026-12-20 472-image internal CPU run (465/472 Top‑1; single run) | Dataset/metric lineage was revised; old 92.50/94.26/90.56 not used as current claims. The 472-image count is an internal image-library set, not accuracy |
| Dish recognition · server ensemble | **Implemented, internal validation** | 4-member serving ensemble: 93.76% Top‑1 (2,511/2,678), internal 25-class validation through the serving path (2026-11-05/06) | Depends on local cache for 4th member; isolated HTTP run loaded 3/4; no population benchmark; old 93.80% subset retired |
| Dish recognition · end-side student | **Implemented, PC-verified + emulator-integrated** | v10 MobileNetV3‑Large student: 92.27% Top‑1 / 98.66% Top‑3, 2,678 internal images, center preprocessing (PC, 2026-12-13) | Device-level accuracy not measured; training/distillation code and weights private; not a real-world accuracy claim |
| On-device ncnn inference | **Implemented & verified on emulator** | FP32 default; 25 demo images 24/25; UI avg 80 ms (includes first image, excludes first model load); async 100/100 sequential, 10/10 concurrent; ncnn/ONNX PC parity 2,678/2,678 | x86_64 API 24 emulator only; no real phone; no first-frame frame-rate claim; missing weights/JS fallback exists |
| INT8 dish variant | **Tested → rejected; not deployed** | PC true ncnn quantization ≈ 4.35 MB; emulator trial 1/25 (collapse); reverted FP32 and removed assets; 24/25 restored | No INT8 accuracy/speed claim; old “100% agreement” is fake-quant simulation only |
| TinyCNN / PTQ / QAT for board | **Research; negative/blocked** | FP32 74.26%, PTQ fake-quant 74.44% on 1,080 internal images, 4 coarse classes; QAT 73.52% abandoned; C header file check 8/8 tensors | No board, no flashing, no firmware run, no MQTT field test; old QAT 75.83% retired; “C header check” ≠ hardware equivalence |
| Whole-meal segmentation | **Research, code path exists** | 49 meal images: segmentation F1 0.503 vs 3×3 grid 0.364 (per-image paired p=0.0077); fallback to grid if weights missing; API integration exists | Small sample; 14 classes covered; default settings not tuned to best 0.532 ablation; no product-level accuracy claim |
| Weight calibration | **Research, not integrated** | ECUSTFD 160 groups: within-class mean MAPE 12.0% (18 classes n≥4); pure-segmentation area r=0.818 | Cross-class MAPE 88–90%; serving uses area share × assumed total mass (default 500 g), grid 80 g/cell; no HX711 validation |
| Edge–cloud cascade | **Offline research only** | `eval_cascade_analysis.py`; e.g. 91.11% at 55.7% escalation on internal val 1080 | No cascade routing in production code; TinyCNN is 4-class coarse; not a deployed feature |
| AI dietitian | **Implemented; online path not re-verified** | Optional external LLM backend, key encrypted at rest; offline knowledge/guidance fallback shown in UI tests | Latest verification did not call a paid reply; online timeout/context/quality not re-tested; not medical advice |
| Model OTA | **Experimental, default off** | Signature manifest, SHA/file-size/class-count verification, generation dirs, rollback/blacklist, path-safe distribution; T1 and T3–T7 emulator evidence (T2 public hosting and the T5 cancel path were not separately verified) | Public HTTPS end-to-end incomplete; real-device install/TLS/cancel details not certified; flag default false |
| MQTT / RK2206 board bridge | **Prototype, hardware absent** | C firmware source, Python MQTT/WebSocket bridge, protocol docs | Board not received; never flashed; no serial/hardware/MQTT test; firmware/configuration are not part of this portfolio |
| Face login | **Code exists; not showcased** | Backend module + tests exist; historical audits found liveness/frame issues | No latest end-to-end/real-device verification; not claimed complete; none of its implementation/data is in this portfolio |
| Health records, trends, reports, recipes, cooking | **Implemented & emulator-verified** | UI and backend support: history, nutrition, report, leaderboard, recipes, guided cooking/timer; 206 tests and screenshot evidence | Health/medical claims limited to general wellness tracking; not medical advice; real paywall/online sync not in scope |
| Automated tests and static gates | **Local evidence** | 206/206 UI; 192 passed + 1 skipped backend (full local tree); route/model-hash/release-hook/UI-safety checks; screenshots | Private repo Actions disabled; no remote CI claim; test tree is not fully in portfolio; small-sample performance checks are not CI regression gates |
| Performance & regression evidence | **Manual one-off studies** | 30/472-image CPU runs; 15-image CPU/CUDA encoder; 04R-A real HTTP single-concurrency baseline; emulator demo; logs and limits recorded | Not automated; not multi-round; not production; many caveats (3/4 members, CPU shim, emulator, internal data). See [inference-performance.md](../benchmarks/inference-performance.md) |
| Privacy / data protection | **Implemented controls; not certified** | Default loopback, JWT, scrubbed logs, upload checks, key encryption, scoped local storage, demo isolation, no real DB in portfolio | Not a privacy impact assessment; data retention/consent, cloud data transfer, biometric handling need separate review before any real deployment |

## 3. Current development state vs. earlier committed snapshots

At the snapshot, the source existed in multiple local worktrees (old research master, newer client, integrated UI, backend integration, performance branch) plus private branches. Not all local work was merged/pushed. For example:

- the preserved **2026-12-21** UI branch contained later history/record/cooking fixes and **206** unit tests, while an earlier committed snapshot had **198**;
- the **472-image** profiling result lived in a later performance branch, not in an earlier backend snapshot;
- the backend integration tree contained the complete 192-test suite, while a sanitized backend snapshot carried only a few tests;
- a new homepage iteration on 2026-12-20 was not included in the final screenshot set because its verification was incomplete.

Consequently, this portfolio never combines numbers from incompatible trees into a single “latest” headline. Its claims are anchored to specific dates, models, test sets and environments; its visuals come from the reviewed 2026-12-20/21 UI verification set.

## 4. Retired figures and negative results (kept deliberately)

| Figure / claim | Disposition |
|---|---|
| 92.50 / 94.26 / 90.56 ingredient line | Old pre-clean/previous-generation research; **not current** and not used as headline |
| 92.69 / 90.83 (older snapshot README) | Older data/model generation; superseded |
| 93.80% (2,510/2,676) | Retired 2,676 subset (two >5 MB uploads rejected); current documented value is 93.76% on 2,678 |
| 94.06% five-member dish teacher | Offline experiment only; serving uses four members |
| 75.83% TinyCNN QAT | Old dataset; QAT later 73.52% and abandoned |
| 100% INT8 agreement | Fake-quant simulation agreement, not deployment; actual emulator trial failed (1/25) |
| 12.0% weight MAPE | Within-class mean only; cross-class 88–90%; not integrated |
| “24/25 device accuracy” | Demo-set link check on an **x86_64 emulator**; not accuracy or a phone |
| DAWE 78.65% | Requires target-label calibration; unsupervised alternative below voting; research boundary, not current headline |
| “CI green” | Private repo Actions disabled; local gates only; no remote run |

## 5. What must happen before a public release of the *original* project

This portfolio is ready for **private review** only; the following separate work is required before exposing the original system or its source tree:

1. Rotate/revoke any credentials that may have been exposed, and carry out source-hygiene cleanup/history review in an isolated copy before any original-source release.
2. Keep privacy-sensitive source material (identity, health/biometric records, unpublished research and related documents) private unless a separate publication review explicitly clears it.
3. Review licences of datasets/models and the mixed client/backend licensing before distributing any source or weights.
4. Make remote CI (if desired) reproducible and non-destructive; keep Actions disabled until reviewed.
5. Finish real-device validation, online HTTPS OTA, live AI dietitian evaluation and any hardware/MQTT work before claiming them.
6. Re-run evaluation and performance under a locked environment for any figure intended as a public headline.

The portfolio stops at private review and waits for the owner's explicit public-release decision.
