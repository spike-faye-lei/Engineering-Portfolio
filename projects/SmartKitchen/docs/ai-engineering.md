# AI Engineering / AI 工程：实现、实验与否决

> **This is a case study, not a recipe.** It describes what was built, what the evidence supports and what failed — without publishing model weights, datasets, label maps, teacher logits, training/distillation code, compression code, internal prompts or the full evaluation pipeline. Statuses follow [project-status.md](project-status.md). The one-page visual is [ai-model-decisions.svg](../assets/diagrams/ai-model-decisions.svg).

## 1. Task landscape

SmartKitchen's AI work spans several different tasks. They must not be collapsed into one "accuracy":

| Task | Classes / labels | Role in the product | Status |
|---|---:|---|---|
| Dish classification | 25 Chinese home-style dish classes | Server serving + on-device student | Internal validation; server and edge paths reported separately |
| Ingredient classification | 15 ingredient classes | Earlier research line; edge/ensemble experiments | Historical/pre-clean figures excluded; one 2026-12-20 472-image internal CPU study exists |
| Whole-meal analysis | 14 of 15 ingredient classes mapped from FoodSeg103 for the study | Meal analysis with segmentation/grid fallback | Research, small sample |
| Board coarse classification | 15 classes → 4 coarse groups | TinyCNN firmware/PTQ/QAT research path | Simulation only; no board |
| Generic dish extensions | e.g. 101-class Western / 256-class Japanese | Code exists; some models load | Not re-evaluated in the latest evidence; not headline |

The public claims use only the **25-class dish** and clearly labelled research results. The earlier ingredient-line numbers (92.50 / 94.26 / 90.56 etc.) are not current and are intentionally not repeated as achievements.

---

## 2. Multi-model ensemble (server, 25-class dish)

The server serving path combines **four heterogeneous members**:

1. a CLIP-based classification head,
2. a DINOv2-probe classifier,
3. a complementary fine-tuned head, and
4. a further fine-tuned head that depends on a locally cached CLIP JIT model.

They produce class probabilities that are combined at serving time; exact weights, temperature, preprocessing parameters and classifier training details stay private. This is **late fusion/ensemble inference**, not an LLM multi-agent system.

### Evidence and boundaries

| Metric | Value | Scope |
|---|---:|---|
| Top‑1 | **93.76% (2,511 / 2,678)** | Internal 25-class validation set, real serving path, 2026‑11‑05/06 |
| Conservative lower bound | 93.73% (2,510 / 2,678) | Same internal source-of-truth record |
| Retired subset | 93.80% (2,510 / 2,676) | Two >5 MB uploads were rejected; not comparable to the 2,678 full set and not used as current |
| Offline five-member teacher | 94.06% | Offline experiment only; the fifth member is not wired into serving |

**Operational limits:** if the local CLIP JIT cache is missing, the fourth member is skipped; an isolated 2026-12-20 HTTP run therefore loaded **3/4** members and is not comparable to the 4-member headline. The evaluation is an internal set; there is no neutral external benchmark for the 25-class task, and no claim of general-world accuracy.

**Why this matters for AI engineering:** the ensemble gave a measurable internal gain, but the project did not pretend that offline teacher gains automatically became serving gains. The honest delivery unit is the validated serving configuration and its operational dependencies, not the best offline number.

---

## 3. Knowledge distillation and the on-device student

The edge model packaged for emulator verification is a **distilled MobileNetV3‑Large student (v10)**: the teacher ensemble's soft targets were used to train a smaller student that can run under ncnn on the device path. It was verified in the x86_64 emulator, not on a retail phone or in production. The full teacher composition, loss weighting, schedules, logits, data and checkpoints remain private; this document intentionally describes only the architecture-level approach and outcomes.

| Metric | Value | Scope |
|---|---:|---|
| Top‑1 | **92.27%** | Internal 2,678 images, 25 classes; **center** preprocessing aligned with the App; PC evaluation (2026‑12‑13) |
| Top‑3 | **98.66%** | Same set |
| Historical `stretch` pre-processing | 92.35% Top‑1 / 98.77% Top‑3 | Same PC re-evaluation; difference from center is small; per-image agreement 2,658/2,678 (99.25%) |
| Historical headline (stretch) | 92.31% | Earlier reported value; superseded in this portfolio by the App-aligned 92.27% |
| Device accuracy | **Not measured** | The emulator 24/25 demo set is a link check, not a paired validation accuracy |

**What is real:** a smaller student exists, runs in the packaged ncnn path on the emulator, and achieves a comparable PC-level internal result. **What is not:** real-phone accuracy, real-phone latency, energy or memory; nor a claim that the student performs as well as the four-member server on all inputs. The emulator result 24/25 retains a real error (清淡素食餐 → 口水黄瓜) and the UI explicitly says it is not an accuracy score.

**Why it matters:** the project treats distillation as a **deployment decision with an evidence boundary**, not as a free accuracy claim. The student is good enough for a useful offline experience; the public portfolio keeps PC and device claims separate.

---

## 4. On-device ncnn inference: FP32 works; INT8 was rejected

### 4.1 Packaged state

- The packaged client assets are **FP32** ncnn models plus a JS fallback; `INT8` assets are **not** present in the app.
- The native runtime wraps ncnn through ArkTS/NAPI; weight hashes are checked before use; missing/corrupt assets fall back rather than crash.
- The release/QA path turns test hooks off and includes static checks for release hooks.

### 4.2 Emulator evidence

| Check | Result |
|---|---|
| 25 built-in demo images (dish path) | **24/25** correct; error 清淡素食餐 → 口水黄瓜 retained |
| UI-displayed average | **80 ms** across the 25 images; includes the first image, excludes initial model loading; not independently instrumented |
| Async stress | 100/100 sequential, 10/10 concurrent (functional check, not a latency benchmark) |
| PC ncnn vs ONNX parity | 2,678/2,678 per-image agreement (max probability delta 0.0011) — **PC gate only**, not device accuracy |
| Hardware | HarmonyOS API 24 **x86_64 emulator**; not a retail phone |
| Real phone | **Not verified**: accuracy, frame rate, thermal, memory, camera, TTS |

### 4.3 The INT8 attempt and why it was removed

| Stage | Outcome |
|---|---|
| PC-side true quantization | ncnn dish INT8 param/bin ≈ **4.35 MB** (4,352,496 B), calibrated on 400 validation images; report explicitly said device accuracy/latency not yet tested and that FP32 was not replaced |
| Older "INT8 92.31 / 100% agreement" | **PyTorch fake-quant simulation** agreement, not an ncnn2int8 deployment or device test. Not used as deployment evidence |
| Emulator trial (2026-12-15) | Temporary build using dish INT8 as default: only **1/25** demo images correct; predictions collapsed mostly to one class |
| Final state | Reverted to FP32; removed INT8 assets; retested 24/25. **No INT8 deployment claim.** |

**Why this is a strength, not a weakness:** the project tested the real artifact on the relevant path. A calibration report that looks good while the quantized model collapses on the emulator is exactly the kind of gap an AI engineer should catch before shipping. Keeping the negative result makes the rest of the evaluation more credible.

---

## 5. TinyCNN, PTQ, QAT and the MCU board path

This is a **separate research line for a board target**, not the app's dish model.

| Item | Result | Limit |
|---|---:|---|
| Task | 15 ingredient classes → 4 coarse groups | Coarse classification; not comparable to 25-class dish accuracy |
| TinyCNN size | ~6K parameters; 32×32 input | Research model |
| FP32 | 74.26% (802/1,080) | Internal 1,080-image set, PC |
| PTQ fake-quant | **74.44%** (804/1,080); FP32/INT8 prediction agreement 99.17% | Python simulation; not firmware execution |
| C weight-header check | 8/8 tensors matched the exported quantized file | File-level equality; does **not** prove on-board inference |
| QAT | **73.52%** after data expansion; below PTQ; abandoned | Old 75.83% belongs to earlier 4,339-image data; do not quote |
| Board/RK2206 status | Firmware source, docs, weight files exist | Board not received; never flashed; no serial/hardware/MQTT run |

The earlier MobileNetV3‑Small PTQ/QAT experiment also failed to produce a useful quantized model and was not adopted. The project records both negative paths rather than claiming a successful QAT deployment.

---

## 6. Whole-meal segmentation, area and weight estimation

### 6.1 Segmentation vs grid

| Metric | Segmentation | 3×3 grid |
|---|---:|---:|
| Set-level precision | 57.5% | 32.6% |
| Set-level recall | 44.6% | 41.1% |
| Set-level F1 | **0.503** | 0.364 |
| False positives / misses | 37 / 62 | 95 / 66 |

- **Dataset:** 49 whole-meal images selected from FoodSeg103 test data (≥2 mappable ingredients); 14 classes covered; 112 true image-ingredient pairs.
- **Statistics:** paired per-image F1 0.498 ± 0.313 vs 0.358 ± 0.291; paired t = 2.782, **p = 0.0077**; recall difference not significant (p = 0.5032).
- **Ablation:** 24 parameter combinations were tried; the best F1 0.532 was **not** made the default; the default remains 0.503.
- **Fallback:** if segmentation weights are unavailable, serving can fall back to 3×3 grid analysis. That keeps the product functional; it is not an accuracy claim.

**Limits:** small sample, one research model, selected label space, no external population validation. The 0.503 figure is a research result, not production meal accuracy.

### 6.2 Weight calibration (ECUSTFD study)

| Scope | Result |
|---|---|
| Within-class regression, 18 classes with n≥4 (160 groups; 154 masks) | Mean **MAPE 12.0%**, mean R² 0.127 |
| Cross-class direct calibration | bbox MAPE **88.0%**; mask MAPE **89.5%** — not viable |
| Leave-one-class-out | bbox 96.1%; mask 90.4% |
| Pure segmentation mask area vs annotated area | Pearson r = 0.818; end-to-end (with classifier) r = 0.451 |
| Product serving | Area share × assumed total mass (default 500 g; adjustable 100–1500 g); grid 80 g/cell |
| HX711 scale / absolute sensor | Not done; pending hardware |

**Do not say “the app estimates weight with 12% error.”** The product does not integrate the calibrated method; 12.0% is a narrow class-conditional research result. The honest product description is heuristic portion estimation requiring user adjustment.

---

## 7. Edge–cloud cascade and domain adaptation: research boundaries

### 7.1 Cascade

An offline study evaluated a TinyCNN 4-class gate that would route some images to a larger 15-class cloud model. On internal validation 1,080 images: pure cloud 92.50%, top‑1 routing 73.06%, top‑2 routing 85.93%, confidence-gated 91.11% at 55.7% escalation. **No cascade routing exists in production.** The app uses explicit offline/online paths, not an automatic client-server gate. See [edge-cloud-design.md](edge-cloud-design.md).

### 7.2 Domain-adaptive weighting (DAWE)

An earlier research line studied weighting ensemble members using domain information. A target-label-calibrated variant reached 78.65% on a 4-class external Food‑11 subset vs an equal-weight 71.35%. However, the **unsupervised** variant scored 73.11%, below majority voting at 75.15%, and the target-label assumption is not available in a real deployment. This is a measurement of applicability boundaries, not a product feature. It is excluded from current headline accuracy.

---

## 8. Model versioning, delivery and OTA

Model updates are treated as a **software-supply-chain problem**, not just a file download.

| Control | What it does | Verified status |
|---|---|---|
| Canonical manifest + RSA‑2048 signature | Binds version, file hashes, sizes, class count and compatibility metadata; tamper/wrong-slot/local-file changes rejected in tests | Emulator T1 verification; signing key kept offline and not in repo |
| SHA‑256 / size / class-count checks | Rejects corrupt or mismatched downloads; class count comes from model metadata and is rechecked | Tested on real model files and emulator scenarios |
| Generation directories + active/previous pointer | Keeps at most two generations; failure rolls back to previous/built-in and blacklists the bad generation | Emulator rollback drills; real-device install not certified |
| Path-safe distribution endpoint | Strict allowlist + resolved containment; raw manifest bytes preserved for signature stability; immutable cache headers | Local tests cover traversal/symlink/illegal names; no auth on artifacts by design |
| Release hardening | Feature flag default OFF; test hooks default false; obfuscation rules keep manifest fields | Static gates / release builds; T7 emulator verification |
| Public end-to-end | HTTPS manifest host, streaming download, cancel, retry, memory measurement | **Incomplete:** public tunnel attempts failed; 17 MB via agent not verified; no real-device HS certification |

**Status: experimental.** The engineering value is the signature/rollback/fail-safe design and evidence discipline; it is not a claim of a live production update service.

---

## 9. Optional AI dietitian

The backend can call an external LLM (OpenAI-compatible provider) with user context and recent nutrition records. The API key is stored with encryption-at-rest in the private backend design and masked in responses. Without a configured key or connection, the client uses an offline knowledge/guidance path and labels it **离线回答**.

**Evidence boundary:** the latest UI verification exercised offline fallback only and did not request a paid reply. The online path (latency, quality, timeout/fallback) was not re-verified in the 2026-12 evidence and is not presented as validated. This is not medical advice; any health suggestion is generic wellness support.

---

## 10. Model/evidence discipline: why so many “do not use” notes?

The project accumulated multiple data generations and papers. Rather than letting old numbers leak into new claims, it keeps an authoritative numbers table and marks retired values. Examples kept in this portfolio:

- old ingredient-line 92.50 / 94.26 / 90.56 → not current;
- subset 93.80% → retired after upload-limit handling changed;
- teacher 94.06% → offline only;
- QAT 75.83% → old data, QAT later worse than PTQ;
- INT8 100% agreement → fake-quant simulation, emulator artifact failed;
- weight MAPE 12.0% → within-class research only;
- 24/25 → emulator demo, not accuracy.

This discipline is the core AI-engineering signal: **the ability to state clearly which claim a result does and does not support.**

---

## 11. What would be improved next

1. Lock a reproducible evaluation environment and re-run current dish serving/student metrics with multiple seeds; add external-domain evaluation for 25 classes.
2. Real-device paired evaluation for the ncnn student (accuracy, latency, memory, thermal) before any device claim.
3. Fix INT8 calibration/runtime or keep the negative result; never present fake-quant agreement as deployment.
4. Make the weight-calibration study into a properly integrated, validated path only if absolute weight accuracy is a real user need and can be validated with a scale.
5. Add automatic regression thresholds for key metrics and performance, not just one-off reports.
6. Decide which model/quantization components can be released under what licences; most current weights cannot be redistributed.
7. Finish or clearly park the board/MQTT and public-OTA work; do not carry them in product copy as features.

---

## 12. What is deliberately not included

Weights, architecture-defining training code, teacher logits, distillation/compression implementation, datasets, label maps, internal prompts, full evaluation scripts, feature caches, real user records and internal service topology remain private. This is a capability showcase, not a technical transfer kit.
