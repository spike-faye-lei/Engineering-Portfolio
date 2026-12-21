# Model Evaluation Evidence / 模型评估证据

> **Bottom line:** the numbers below are **internal validation and research results**, not general-world recognition accuracy. They were extracted from the project's own evaluation records and are reported with the original boundary. No raw data, weights, label maps, training recipes or evaluation code are included in this portfolio.
>
> **结论先行：** 下列数字是**内部验证/研究口径**，不是通用真实场景准确率。所有指标均附数据集范围、类别数、评估方法与限制；本仓库不包含原始数据、权重、标签、训练配方或评测代码。

## 1. What "accuracy" means here / 准确率的边界

- **Task:** 25-class Chinese home-style dish classification ("家常菜 25 类") and, separately, a 15-class ingredient research line and a 49-image whole-meal segmentation study. These are different tasks and must not be combined into one "accuracy".
- **Data:** internal evaluation images/labels assembled for this project. Some sets may overlap or be adjacent to training distributions; none is a neutral population sample or an independently collected real-world benchmark.
- The only external-domain signals on record are small and mostly historical (e.g. a 3-class approximate Food-101 mapping). They are not used as headline accuracy.
- Unless stated otherwise, values are **Top‑1 accuracy on the stated internal set**, computed from saved predictions. No confidence interval or repeated-seed variance is claimed for the 25-class headline numbers.

## 2. Current 25-class dish line / 当前 25 类家常菜线

| Evidence | Model / path | Evaluation set | Result | Status |
|---|---|---|---|---:|
| Serving ensemble (2026‑11‑05/06 headline) | 4-member heterogeneous ensemble (CLIP-family heads + DINOv2 probe; one member needs a local CLIP JIT cache) | Internal 25-class validation, **2,678 images** | **Top‑1 93.76% (2,511 / 2,678)**; conservative lower bound 93.73% (2,510 / 2,678) | Current documented serving headline |
| End-side student v10 (2026‑12‑13 recalculation) | MobileNetV3‑Large student distilled from a five-member teacher; center crop aligned with app preprocessing | Same **2,678 images**, 25 classes | **Top‑1 92.27%**, Top‑3 98.66%; stretch preprocessing 92.35% Top‑1; center/stretch agreement 2,658/2,678 | **PC evaluation**, not device accuracy |
| Five-member teacher | Offline five-member ensemble | Same internal set | 94.06% Top‑1 | **Offline experiment only**, not wired into serving |
| Synthetic stress set | Student v10 on Qwen‑Image‑generated images | **9 classes × 30 = 270 images**, 1024²; not real photography and not the full 25 classes | Top‑1 **64.81% (175/270)**, Top‑3 85.56%; weak classes: 百万英镑套餐 0/30, 香蕉牛奶 1/30, 面包 14/30 | Research-only domain-shift signal |
| External 3-class reference | Student / teacher on a 3-class approximate Food‑101 mapping | 750 external images, 3 approximate classes | 21.47% (student) / 27.20% (teacher) | Historical domain-gap reference; not comparable with internal 92.27% |

**Important notes / 必须同框的说明**

- **93.76% is an internal-served, four-member result**, not a neutral external benchmark. It comes from the project's own 2,678-image validation set. The earlier 2,676-image run (93.80%, two uploads rejected at the 5 MB limit) is a retired subset and should not be quoted as the current value.
- **The four-member headline depends on a local model cache**: during an isolated 2026‑12‑20 HTTP run the fourth member was unavailable and the path ran with 3/4 members. That latency run is therefore not directly comparable to the 93.76% result.
- **92.27% is a PC-side evaluation** of the on-device student. The 24/25 emulator demo result is a link/UI sanity check, not a device accuracy measurement. There is **no real-phone accuracy** on record.
- The synthetic stress set is deliberately reported as a **negative/weakness signal**: average accuracy drops sharply under generated domain shift. It is not a 25-class accuracy figure and should not be used as a headline.
- Old ingredient-line results (92.50 / 94.26 / 90.56 etc.) were generated before later data-cleaning and line revisions; they are intentionally **not** used here as current claims. See §6.

## 3. Whole-meal segmentation and weight estimation (research) / 整餐分割与克重研究

### 3.1 Segmentation vs 3×3 grid

| Item | Value |
|---|---|
| Dataset | **49 whole-meal images** selected from FoodSeg103 test split (≥2 mappable ingredients); 14 of the 15-class vocabulary covered; **112 true image-ingredient pairs** |
| Method | YOLO11L-seg instance masks mapped to the 15-class vocabulary vs a 3×3 grid baseline |
| Set-level F1 | **Segmentation 0.503** (P 57.5% / R 44.6%) vs **grid 0.364** (P 32.6% / R 41.1%) |
| Error counts | Segmentation: 50 hit / 37 false positive / 62 miss; grid: 46 / 95 / 66 |
| Paired test | Per-image F1 0.498 ± 0.313 vs 0.358 ± 0.291; paired t = 2.782, **p = 0.0077**; recall difference not significant (p = 0.5032) |
| Ablation | 24 parameter combinations on the same 49 images; best F1 0.532 (conf 0.3, min side 64 px) was **not** made the default; default remains 0.503 |
| Boundaries | Very small sample; selected/mapped label space; one research model; missing segmentation weights fall back to 3×3 grid; not a 25-class accuracy, not a general meal-recognition benchmark |

The real endpoint has a fallback: if segmentation weights are unavailable, the meal path can use 3×3 grid analysis. That is an engineering fallback, **not** an accuracy claim for either mode. No production deployment of the 0.503 figure is claimed.

### 3.2 Weight calibration

A separate ECUSTFD analysis tested image area → mass calibration:

| Scope | Result |
|---|---|
| Class-conditional (within-class) regression, 18 classes with n ≥ 4 (160 groups; 154 masks) | Mean **MAPE 12.0%**, mean within-class R² 0.127 |
| Cross-class direct bbox / mask calibration | MAPE **88.0% / 89.5%** — not viable across food types |
| Leave-one-out per-class generalization | bbox 96.1% / mask 90.4% MAPE |
| Current serving behavior | Area share × assumed total mass (default 500 g; 100–1500 g adjustable); 3×3 grid uses 80 g per cell — **not** the ECUSTFD class-conditional calibration |
| HX711 scale / absolute sensor validation | Not performed; pending hardware |

**Do not cite 12.0% as end-to-end weight error.** It is a small, class-conditional research result; the product uses a heuristic mass assumption and has no calibrated absolute-weight claim.

## 4. TinyCNN, PTQ, QAT and INT8: what is not deployed / 未部署的量化路线

### 4.1 TinyCNN (board research path)

| Item | Result | Boundary |
|---|---:|---|
| Task | 4 coarse categories mapped from 15 ingredient classes | Different from the 25-class dish task and from full 15-class classification |
| FP32 | 74.26% (802/1,080) | Internal 1,080-image validation, PC |
| PTQ (fake-quant simulation) | **74.44%** (804/1,080); FP32/INT8 prediction agreement 99.17% | Python simulation; **not** a board or firmware run |
| C weight-header check | 8/8 tensors matched the exported fake-quant file | File-level weight comparison only; does **not** prove on-board inference |
| QAT | **73.52%** after data expansion; lower than PTQ; abandoned | Earlier 75.83% came from an older 4,339-image dataset and is **retired**; do not quote it |
| Board | Board not received; no flashing, no serial/runtime test, no MQTT field deployment | Firmware/protocol source + docs exist; hardware validation pending |

The separate MobileNetV3‑Small PTQ/QAT attempt also failed to converge/usefully quantize and was not adopted. It is not a delivery claim.

### 4.2 INT8 on the app's dish path — tested and rejected

| Stage | Outcome |
|---|---|
| PC-side true ncnn quantization (2026‑11‑06) | Dish INT8 artifacts ≈ **4.35 MB** (param + bin; 400-image calibration). Report explicitly said device accuracy/latency not yet tested and the artifact was not substituted into the app. |
| “100% agreement” in older notes | This was a **PyTorch fake-quant simulation** agreement, not an ncnn2int8 deployment or device result. It is not used as evidence of deployment. |
| Emulator trial (2026‑12‑15) | Temporary package with dish INT8 as default: only **1 / 25** demo images correct; outputs collapsed mostly to one class. |
| Final state | Reverted to FP32, removed INT8 assets; 24/25 demo set restored. **INT8 is not deployed and has no accuracy/speed advantage claim here.** |

TinyCNN PTQ (a different 4-class board model) is also simulation-only and must not be conflated with the app’s dish model.

## 5. What is verified vs what is a hypothesis / 已验证 vs 假设

| Claim | Verdict |
|---|---|
| 4-member dish serving can reach 93.76% Top‑1 on the internal 2,678-image set | Supported by the project's documented evaluation; internal scope only |
| Student v10 reaches 92.27% Top‑1 on the same PC-evaluated internal set with center preprocessing | Supported; PC only |
| The app can run a quantized INT8 dish model well | **Rejected on emulator** (1/25); not deployed |
| TinyCNN PTQ 74.44% proves firmware/board equivalence | **Not supported**; simulation/file check only; board absent |
| 12.0% MAPE is the product's weight error | **Not supported**; class-conditional research only; product uses area-share heuristic |
| Segmentation F1 0.503 is production meal accuracy | **Not supported**; 49-image research result; fallback is used when weights are missing |
| The model is accurate on arbitrary real-world photos | **No such claim**; no external population benchmark / real-phone accuracy on record |

## 6. Retired or excluded numbers / 退役或不应引用的数字

| Number in older READMEs/notes | Why not used here |
|---|---|
| 92.50 / 94.26 / 90.56 (15-class ingredient line) | Pre-clean/old validation lineage; later cleaning and model revisions changed the reference values. Not current for this portfolio. |
| 92.69 / 90.83 in an older snapshot README | Older Fruits 360 data/model generation; superseded. |
| 93.80% (2,510/2,676) | Retired 2,676-image subset (two uploads rejected by 5 MB limit); current documented value is 93.76% on the 2,678 set. |
| 94.06% | Offline five-member teacher experiment; serving uses four members. |
| 75.83% TinyCNN QAT | Older 4,339-image dataset; QAT was later 73.52% and abandoned. |
| DAWE 78.65% (+7.30 pp external) | Requires target-label calibration; unsupervised variant scored below voting; research applicability boundaries. Not a general product accuracy claim. |
| 12.0% ECUSTFD MAPE | Class-conditional only; cross-class error is ~85–90%; not integrated into serving. |
| 24/25 emulator demo | A link/demo-set check, not accuracy; emulator only. |
| 98.52% (465/472) 15-class CPU image set | Internal image-library set in a single profiling run, possible training overlap; not an external accuracy. Included only in inference-performance as a benchmark-set context. |

## 7. Reproduction boundary / 复现边界

The raw evaluation records, feature caches, datasets, weights, teacher logits and scripts remain private. Exact reproduction requires the private environment and is not offered by this portfolio. What this repository does provide is a traceable account of which numbers belong to which task/version/scope and which claims are intentionally not made.
