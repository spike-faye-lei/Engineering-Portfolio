# Inference & Performance Evidence / 推理与性能证据

> **Read this first / 先读边界**  
> All measurements below are local, small-sample evidence from the project's own development machine and an **x86_64 HarmonyOS emulator**. They are not production service-level objectives, not real-phone measurements, and not independent reproduction. Raw logs, weights, datasets and scripts are not included in this portfolio.
>
> 以下数据均来自项目自身开发机与 **x86_64 HarmonyOS 模拟器** 的本地小样本实测，不是生产 SLA、不是真实手机结果，也不是第三方独立复现。原始日志、权重、数据与脚本不随本仓库提供。

## 1. Measurement map / 口径地图

| Layer / 层级 | What is timed / 计时包含 | What is excluded / 不包含 | Evidence |
|---|---|---|---|
| Pure CLIP image encoder | `encode_image` forward on one preprocessed tensor | Image decode, preprocessing, HTTP, feature fusion, full ensemble | 15 images, CPU vs RTX 4060 Laptop |
| Local ingredient ensemble | File open, PIL RGB conversion, `predict_once` (zero-shot + MobileNet + DINOv2) | HTTP, server queue, mobile radio, app UI | 30-image runs and a 472-image thread comparison |
| Local HTTP backend (04R-A) | Real FastAPI request: auth, decode, preprocess, model forward, postprocess; client/server wall time reported separately | Concurrency, real network, mobile client; full four-member dish ensemble (only 3/4 loaded) | 2026‑12‑20, 5 scenarios, n=30 each |
| Server dish serving path | Client-observed request wall time: decode, pre-scale, four-member ensemble | Concurrency, network/Wi‑Fi, mobile decode, user-confirmation UI | 2026‑11‑05/06 report |
| On-device emulator | 25 demo images through the app self-test panel; average shown by the UI | App start/model loading (per `BENCHMARK.md`), real phone, retail camera | API 24 x86_64 emulator |
| Real-phone end-to-end | — | Not measured / not claimed | No evidence |
| Production load / concurrency | — | Not measured / not claimed | No evidence |

**Do not compare rows across layers as if they were the same benchmark.** In particular, an encoder-only number is not an end-to-end latency, and an emulator UI average is not a phone frame rate.

---

## 2. On-device emulator: dish demo set / 端侧菜品演示集

| Field | Value |
|---|---|
| Evidence date | 2026‑12‑20 / 2026‑12‑21 |
| Runtime | HarmonyOS API 24 **x86_64 emulator** (`Mate90API24`, 1280×2832); project verification builds, not a retail phone |
| Runtime / precision | On-device ncnn path, **FP32 default**; INT8 assets removed |
| Scenario | “模型实验室” self-test over 25 built-in demo images (dish 25-class path) |
| Sample | 25 images; one inference per image |
| Result | **24 / 25** labelled examples matched; one retained error: 清淡素食餐 → 口水黄瓜 |
| Timing | UI-displayed **average 80 ms** across the 25 images; **includes the first image**; `BENCHMARK.md` states first **model loading** is excluded; not independently instrumented |
| Functional stress (separate) | Async self-test: 100/100 sequential and 10/10 concurrent returned; not a latency/throughput benchmark |
| Limitations | x86_64 emulator, small curated demo set, possible training overlap, no real-device accuracy, no thermal/battery measurement, no P50/P95 |

**Why this is not an accuracy headline:** the screen itself labels the result “未通过 / 仅演示链路，不作准确率”. The demo set is a fixed, built-in sanity set, not a representative hold-out. The complete per-category validation evidence is in [smartkitchen-model-evaluation.md](smartkitchen-model-evaluation.md).

Evidence image: [ncnn emulator panel](../screenshots/06-smartkitchen-ncnn-emulator-panel.png) (re-encoded 224×496 copy; no metadata).

### INT8 attempt / INT8 实测否决

| Step | Recorded outcome |
|---|---|
| Quantized artifact | ncnn dish INT8 param/bin ≈ **4.35 MB** (4,352,496 B; 2026‑11‑06; PC-side conversion/calibration) |
| Emulator trial | Temporary build with the INT8 variant as default: only **1 / 25** demo images correct; outputs collapsed mostly to one class |
| Disposition | Reverted to FP32, removed INT8 assets from the packaged app, retested **24 / 25** |
| Conclusion | **Current INT8 artifact is not usable on the emulator and is not deployed.** This portfolio makes no INT8 deployment, speedup, or accuracy-parity claim. |

The full project also has an independent TinyCNN/QAT research line for a board target; that is a different model and is **not** the app's dish model. See [ai-engineering.md](../projects/SmartKitchen/docs/ai-engineering.md).

---

## 3. Pure CLIP encoder: CPU vs CUDA / 纯 CLIP 编码器设备对照

**Environment:** Windows 11; Intel Core i9‑13900HX (24 cores / 32 threads); 16 GB RAM; NVIDIA GeForce RTX 4060 Laptop GPU (8 GB class); Python 3.11.15; torch 2.5.1+cu121 / torchvision 0.20.1+cu121; offline local CLIP ViT‑B/32; mode where the real encoder is loaded (`model_type == "clip"`).

**Method:** 15 images, one per ingredient class; images decoded and transformed **outside** the timed region; same process, CPU first then CUDA; each device timed a first call and then 15 subsequent calls. Embedding agreement is checked by cosine similarity. Production dispatch was not changed.

| Device | First call | Subsequent mean | Subsequent median | Peak GPU memory |
|---|---:|---:|---:|---:|
| CPU | 71.49 ms | 69.33 ms | 70.00 ms | — |
| CUDA (RTX 4060 Laptop) | 389.41 ms | **5.65 ms** | 5.58 ms | 599.01 MiB |

- Minimum cosine similarity between CPU and CUDA embeddings: **0.999648** (15 images).
- **Interpretation:** on this local setup, warmed CUDA encoder calls are much faster than CPU; the first CUDA call includes initialization overhead and is slower. This does **not** imply the full app is faster on GPU, because preprocessing, disk/network, ensemble heads, mobile client and scheduling are excluded.
- **Limitations:** one process/order, one GPU, 15 images, no repeated runs, no accuracy evaluation of the GPU path, no production scheduling change.

Raw record: `gpu.log` in the private evidence archive. Private evidence not redistributed.

---

## 4. Local ingredient ensemble: 30-image CPU runs / 本地集成 30 图 CPU 运行

**Environment:** Windows 11; Intel i9‑13900HX (24C/32T); 16 GB RAM; **CPU-only** for these runs (`torch_peak_cuda_bytes = 0`); Python 3.11.15; torch 2.5.1+cu121; offline local weights; `SMARTKITCHEN_TEST_MODE` unset. Model stack: 15-class ingredient ensemble (CLIP zero-shot + MobileNet student + DINOv2 probe). No explicit `OMP_NUM_THREADS` setting was recorded for these runs.

**Method (from the benchmark script):** load models; run one first inference (reported separately); then time all 30 images (two per class from an internal image directory), including the first image again; timing covers file open, PIL RGB conversion and `predict_once`. P95 is nearest-rank. Raw runs are single executions; power, cache state and background load were not controlled. The model log labels the ensemble with an old internal estimate; that banner is **not** used here as a metric.

| Run / role | Models loaded | Load incl. import | First inference | Mean | P50 | P95 | Peak RSS | Label matches |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A · baseline record (`bench.log`) | 3 | 24.59 s | 358.41 ms | **202.57 ms** | 194.85 ms | 281.56 ms | 2094.64 MiB | 30/30 |
| B · before weight-read change (`before-read.log`) | 3 | 85.10 s | 564.25 ms | 258.47 ms | 238.98 ms | 395.20 ms | 2097.07 MiB | 30/30 |
| C · after weight-read change (`after-read.log`) | 3 | 65.52 s | 554.82 ms | 272.89 ms | 259.39 ms | 446.41 ms | 1960.38 MiB | 30/30 |

**What the B/C pair shows — and does not show:**

- Both runs had 30/30 label matches and 0 failures; predictions were identical sample-by-sample.
- The code change was intended to read the local CLIP weights once instead of twice, preserving FP32. In this pair, load time was lower after the change (85.10 s → 65.52 s).
- Warmed inference mean and P95 were **higher** in the “after” run. With one uncontrolled run each, system load and cache state cannot be separated from the change; **this is not evidence of an inference speedup or regression**.
- Run A is a separate baseline documentation run and is not comparable to B/C as a controlled A/B pair.

**Limitations:** 30 internal images, possible overlap with training data, single run per configuration, desktop CPU, no HTTP/server queue, no confidence calibration, no repeated trials. Label matches on this set are **not** a generalization accuracy estimate.

---

## 5. Thread-count profiling experiment: 472 images / 472 图线程对照

**Environment and scope:** local Windows workstation, real CLIP + MobileNet + DINOv2 (15-class ingredient stack), test mode off, `HF_HUB_OFFLINE=1`. Separate processes with 4 and 24 CPU threads (OMP/MKL matched to the same value), 472 images selected from an internal evaluation manifest; first image used for warm-up; every later image included. This is an experiment on a **specific internal image set**, not a review-set accuracy benchmark.

| Threads | Load | First image | Mean | P50 | P95 | Peak working set | Top‑1 matches | Top‑3 matches | Errors |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 24 | 8.03 s | 278.94 ms | 207.95 ms | 203.34 ms | 239.74 ms | 2322.5 MiB | 465 / 472 | 472 / 472 | 0 |
| 4 | 10.46 s | 238.38 ms | **160.41 ms** | 153.20 ms | 218.74 ms | 2296.4 MiB | 465 / 472 | 472 / 472 | 0 |

- In this single run, 4 threads had a **22.9% lower mean** and lower P95 than 24 threads, with slower model loading. The direction is plausible for CPU contention/oversubscription, but this was one run with uncontrolled power and system cache; treat it as a profiling lead, **not** a tuned production setting.
- The 465/472 match count belongs to this internal 472-image set. It is **not** comparable to the 25-class validation figure (different task, data and counts). Do not quote 465/472 as a generalization accuracy.
- Includes file decode + preprocessing + ensemble inference; excludes HTTP, concurrency, mobile client, queueing.

Record: `BENCHMARK.md` of the CPU-profiling worktree (2026‑12‑20). Raw logs not included.

---

## 6. Local HTTP backend baseline (04R-A, 2026‑12‑20) / 本机真实 HTTP 后端基线

This is the closest evidence to a **service-level** latency measurement in the project. It ran on an isolated copy of the backend with real weights and real JWT over localhost; model and server work were timed separately. It is still **not** a production or concurrency benchmark.

**Environment:** Windows 11; Intel i9‑13900HX (24C/32T); 15.7 GiB RAM; RTX 4060 Laptop **present but not used for inference**; Python 3.11.15; torch 2.5.1+cu121 / torchvision 0.20.1 / FastAPI 0.140.0 / uvicorn 0.51.0; `OMP_NUM_THREADS=12`; isolated data copy; temporary DB and disposable account; one client, one request at a time; localhost only.

**Critical caveats (must appear with any number):**

- The isolated run used a CPU float32 compatibility shim (the default local fallback was fp16/mixed); this is **not unmodified native source performance**.
- The 25-class dish path loaded **3 of 4 members**: the 4th requires a local CLIP JIT cache absent from the isolated copy. It is therefore **not comparable** to the 4-member 93.76% evaluation.
- One fixed image per scenario, 30 hot requests per scenario after 3 warm-ups; no concurrency, background-load control or multi-worker test.
- Cold start and first-request latencies are separate; do not mix them with warm P50/P95.

**Cold start (process spawn → `/health` and members ready):** 16.42 s / 16.17 s in two launches; timed session spawn 17.46 s; grid-fallback launch 17.20 s. First server-side requests: single ingredient 373.4 ms, dish 196.9 ms, segmented meal 821.3 ms, 3×3 grid 346.5 ms, nutrition recompute 3.8 ms.

**Warm requests (n=30; values in ms; 0% failures):**

| Scenario | Client mean / P50 / P95 | Server mean / P50 / P95 | Server max |
|---|---:|---:|---:|
| Single ingredient (15-class ensemble) | 296.3 / 299.6 / 316.5 | 276.4 / 280.1 / 298.5 | 300.2 |
| 25-class homestyle dish (3/4 members) | 191.7 / 189.7 / 216.2 | 169.4 / 164.8 / 191.1 | 197.2 |
| Segmented meal (YOLO + instance classifiers) | 615.2 / 615.6 / 657.0 | 597.5 / 599.6 / 638.0 | 644.4 |
| 3×3 grid meal | 256.9 / 257.2 / 293.0 | 236.4 / 230.1 / 270.1 | 273.2 |
| Nutrition recompute | 24.5 / 27.7 / 33.6 | 4.0 / 3.2 / 7.1 | 8.3 |

**Where the time went (server-side hot mean):** single ingredient forward pass 190.7 ms (69.0%) + preprocessing 33.3 ms + decode 11.9 ms + postprocess 40.5 ms; dish forward 148.4 ms (87.6%); segmentation total 429.8 ms (71.9%) + eight instance classifications 144.7 ms; nine-grid nine forwards 214.6 ms; nutrition is a lookup (4.0 ms). Peak process RSS 2,389.3 MiB. A GPU memory counter read ~2,063 MiB peak but inference ran on CPU — it is **not** model VRAM use.

**What this establishes:** the project can separate client wall time, server time, decode, preprocessing, forward and post-processing, and it measures the whole path rather than cherry-picking a forward pass. **What it does not establish:** production throughput, concurrency, network latency, real-phone latency, or native unshimmed performance.

## 7. Server dish serving-path wall time (historical) / 服务路径历史记录

**Evidence:** 2026‑11‑05/06 four-member serving report, local GPU-backed workstation (report records ~6.94 GB free VRAM at run time). The report describes client-measured wall time including image decode, pre-scaling and four-member inference. 2,676 of 2,678 images were accepted; two exceeded the upload-size limit and were rejected.

| Metric | Value |
|---|---:|
| Valid samples | 2,676 / 2,678 |
| Mean | 0.365 s |
| P50 | 0.352 s |
| P95 | 0.408 s |

- This is a **path-level** local measurement, not a pure model number and not a WAN/mobile end-to-end measurement. It does not cover concurrency, cold start, queueing, TLS termination or client-side capture.
- The accuracy attachment from that 2,676-image run is a retired subset figure; use the current internal 2,678-set evidence in [smartkitchen-model-evaluation.md](smartkitchen-model-evaluation.md). No production SLA is implied.

---

## 8. Not measured / not claimed / 未测与不宣称

- Real-phone latency, accuracy, thermal, battery, camera pipeline, TTS, low-memory behavior.
- A statistically robust P50/P95/QPS benchmark: sample sizes are small and runs are not repeated under controlled conditions.
- End-to-end latency from camera capture through model, network, storage and UI.
- INT8 speed/accuracy parity, on-device QAT improvement, developer-board runtime, MQTT field latency, or OTA download performance.
- Independent third-party reproduction. This portfolio provides no runnable weights or harness.

**Reproduction boundary:** the private evidence archive contains raw logs and data; they are excluded here because they include local paths, internal model/data assets and development metadata. The numbers above are transcribed from the project's own records; exact reproduction requires the private environment and is not offered by this portfolio.
