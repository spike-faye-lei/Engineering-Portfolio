# Benchmarks & Verification Evidence / 基准与验证证据

> **先读边界 / Read this first**  
> 下列记录是项目自身开发机、内部评估集、隔离审计副本和 **x86_64 HarmonyOS 模拟器** 上的小样本证据；不是生产 SLA、真实手机结果、通用场景准确率、并发 QPS 或第三方独立复现。原始日志、权重、数据集与测试夹具不在本仓库。  
> These are small-sample records from the project's own workstation, internal evaluation sets, isolated audit copies and an **x86_64 HarmonyOS emulator**. They are not production SLAs, retail-phone results, general-world accuracy, concurrent QPS or independent reproduction. Raw logs, weights, datasets and test fixtures are not included.

## Evidence map

| File | What it covers | Read it with |
|---|---|---|
| [smartkitchen-model-evaluation.md](smartkitchen-model-evaluation.md) | 25-class serving ensemble, distilled student, synthetic stress, segmentation, weight calibration, TinyCNN/QT/INT8 boundaries, retired numbers | Every accuracy row needs its dataset, version and PC/emulator boundary |
| [smartkitchen-inference-performance.md](smartkitchen-inference-performance.md) | Emulator FP32 demo, true INT8 rejection, CLIP CPU vs CUDA, 30-image CPU runs, 472-image thread profile, real local HTTP baseline | Do not compare encoder-only, local ensemble, HTTP and emulator rows as one benchmark |
| [hanlin-verification-evidence.md](hanlin-verification-evidence.md) | Isolated test runs, FACTS anchors, MCP smoke, CI gaps and non-claims | Tests characterise the private audit copy, not this repository |
| [data/README.md](data/README.md) | Tidy CSV transcription of key tables + scope metadata | CSV rows are a convenience over the prose; if they differ, the prose + original audit prevail |

## 1. Model quality at a glance

| Claim | Value | Scope / limit |
|---|---:|---|
| 25-class dish, 4-member serving ensemble | **93.76% Top‑1** (2,511/2,678; conservative bound 93.73%) | Internal validation; fourth member depends on a local CLIP JIT cache; not general-world accuracy |
| Student v10 (MobileNetV3‑Large) | **92.27% Top‑1 / 98.66% Top‑3** | Same 2,678 internal images, center preprocessing, **PC evaluation**; not device accuracy; stretch variant 92.35% |
| Emulator ncnn FP32 demo | **24/25**; UI average **80 ms** | API 24 x86_64 emulator; fixed demo set; not accuracy; average includes first image, excludes first model loading; not independently instrumented; no real phone |
| True ncnn INT8 dish build | **1/25** → rejected | 4.35 MB PC artifact; emulator outputs collapsed; FP32 restored; INT8 assets removed; no speed/accuracy-parity claim |
| Whole-meal segmentation vs 3×3 grid | Set-level F1 **0.503 vs 0.364** on 49 images | Small selected sample, 14 classes, 112 pairs; per-image paired p=0.0077 (mean F1 0.498 vs 0.358); best ablation 0.532 not default; research only |
| Weight calibration (ECUSTFD) | Mean within-class **MAPE 12.0%** | 18 classes with n≥4; 160 groups/154 masks; cross-class 88–90% / 89.5%; not wired into serving; product uses area share × assumed mass |
| Synthetic stress set (9 classes × 30) | Top‑1 **64.81%**, Top‑3 85.56% | Qwen-Image-generated, not real photographs; deliberately kept as a domain-shift weakness, not a headline |
| TinyCNN 4-class board line | FP32 74.26%; PTQ fake-quant simulation 74.44%; QAT 73.52% abandoned | PC/internal 1,080 images; no board, no flashing, no firmware run; do not conflate with the 25-class app model |

**Retired / do not quote as current:** 92.50, 94.26, 90.56 (older 15-class ingredient lineage); 92.69, 90.83 (older Fruits 360 generation); 93.80% (2,676 forced subset; 2 uploads rejected at 5 MB); 94.06% (offline five-member teacher, not serving); 75.83% (older TinyCNN QAT, 4,339 images); old “INT8 100% agreement” from PyTorch fake-quant (not an ncnn deployment); DAWE research numbers; 12.0% as an end-to-end weight error.

## 2. Performance and negative results

| Experiment | Recorded result | Interpretation |
|---|---|---|
| CPU thread count, 472 internal images, 15-class ingredient stack, one run per setting | 4 threads: mean **160.41 ms**, P95 **218.74 ms**, load 10.46 s; 24 threads: mean **207.95 ms**, P95 **239.74 ms**, load 8.03 s; mean −22.9%; both 465/472 Top‑1, 472/472 Top‑3, 0 errors | Plausible CPU contention/oversubscription; single uncontrolled run; **profiling lead, not a production setting**; 465/472 is not a generalization accuracy |
| CLIP weights read once vs twice, 30-image CPU runs B/C | Load **85.10 → 65.52 s**; warm mean **258.47 → 272.89 ms**; P95 395.20 → 446.41 ms; identical sample predictions | Faster load; no evidence of faster inference. One uncontrolled pair; do not claim an inference speed-up or regression |
| Pure CLIP image encoder CPU vs CUDA, 15 images | CPU warmed mean **69.33 ms** vs CUDA **5.65 ms**; CUDA first call 389.41 ms; min cosine 0.999648 | Encoder-only, preprocessed outside timed region; CUDA first call includes init; no production dispatch change; not end-to-end |
| Local real HTTP baseline (04R‑A), 5 scenarios, n=30 hot requests | Server means 4.0–597.5 ms; P95 7.1–638.0 ms; 0% failures; cold start 16.42/16.17 s | CPU float32 compatibility shim; dish path 3/4 members (missing local CLIP cache); one image per scenario; single concurrency; localhost; not native or production |
| Older serving-path wall time (historical) | Mean 0.365 s; P50 0.352 s; P95 0.408 s; 2,676/2,678 valid | Client-observed local path, GPU-backed workstation, retired accuracy attachment; not current accuracy, not WAN/mobile, not concurrency |
| True INT8 try | 4.35 MB artifact; 1/25 emulator; FP32 restored 24/25 | The negative result drove a decision: reject, remove assets, do not advertise compression gains |

Full environment, warm-up, exclusions, per-scenario rows and caveats: [smartkitchen-inference-performance.md](smartkitchen-inference-performance.md). Tidy rows: [data/smartkitchen_thread_profile.csv](data/smartkitchen_thread_profile.csv), [data/smartkitchen_cpu_runs.csv](data/smartkitchen_cpu_runs.csv), [data/smartkitchen_encoder_cpu_cuda.csv](data/smartkitchen_encoder_cpu_cuda.csv), [data/smartkitchen_04ra_http.csv](data/smartkitchen_04ra_http.csv).

## 3. Hanlin Console verification at a glance

| Run (isolated private audit copy) | Collected | Passed | Failed | Skipped | Duration | Notes |
|---|---:|---:|---:|---:|---:|---|
| Default environment | 187 | 185 | 1 | 1 | 86.08 s | Failure: `test_protected_path` expects a hard-coded legacy model-drive path; not a general path-protection failure |
| Expected model-dir environment | 187 | **186** | 0 | 1 | 89.00 s | Skip: real-Ollama smoke (offline). This is the run often quoted as “186 + 1” |
| Portability patch applied, default environment | 187 | **186** | 0 | 1 | 85.25 s | Preflight script in an isolated copy; not applied to the original project |

- The tests are **not in this portfolio**. The 187/186/185 numbers cannot be reproduced from this repository; they characterise the private audit copy.
- Frontend JS syntax checks passed in the snapshot; MCP server protocol smoke returned 6 tools. No real GPU/Ollama run, no real DSH-host E2E and no remote CI verification in this audit.
- Coverages: 38 security, 20 MCP-client, 15 OpenAI gateway, 5 concurrency, 3 generation-pool, 12 vitals, 10 delegate, 5 delegate E2E fake, 6 P6 root-cause, 4 extra-security, 3 eval-guard, 1 Ollama smoke; 5 OpenAI SSE samples etc. are separate portfolio artifacts.
- FACTS strict anchors: 3 drifts in the audited working tree due to uncommitted `main.py` moves; CI invoked non-strict. The `.mjs` path was not covered by the CI JS glob; coverage was non-blocking. Documentation says so rather than displaying a misleading green badge.
- The independent code review in the product is **LLM-as-judge**, not static analysis/security audit/human review; adversarial review is skipped without a second model family.

Full details: [hanlin-verification-evidence.md](hanlin-verification-evidence.md), [data/hanlin_test_runs.csv](data/hanlin_test_runs.csv).

## 4. How the portfolio itself is checked

- `python -m pytest tests/ -q` validates required files, whitelist, sensitive patterns, markdown links, PNG chunks, SVG active content, bilingual key anchors, video magic/size and CSV integrity.
- Selected code: `python -m pytest code-samples/...` → **58 passed, 1 skipped** (skip: Windows symlink permission); Node `node --test code-samples/smartkitchen/client/request_guard.test.mjs` → **6 passed**.
- The evidence files above are copied from the previously audited project documentation and adjusted only for root-level links; tidy CSV rows were transcribed and cross-checked against them. This is not a new experimental run.

## 5. Reproduction boundary

Raw evaluation logs, feature caches, weights, labels, datasets, test fixtures and the full scripts remain private. The portfolio makes traceable which number belongs to which task/version/scope and which claims are intentionally not made. Exact reproduction requires the private environment and is not offered.
