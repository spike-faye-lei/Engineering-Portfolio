# Benchmark data / 基准数据

This folder contains **tidy CSV transcriptions** of key evidence tables in the sibling benchmark documents. They are provided so a reader can inspect, filter or chart the numbers without parsing prose. They are not a new experimental run and do not contain raw logs, data samples, weights or test fixtures.

本目录是相邻基准文档中关键证据表的**可读 CSV 转录**，方便筛选与作图；不是新跑的实验，也不包含原始日志、数据样本、权重或测试夹具。

| File | Rows | Source | Notes |
|---|---:|---|---|
| [smartkitchen_model_evaluation.csv](smartkitchen_model_evaluation.csv) | 20 | [smartkitchen-model-evaluation.md](../smartkitchen-model-evaluation.md) | Model/accuracy/research rows; read `scope` and `status` every time |
| [smartkitchen_thread_profile.csv](smartkitchen_thread_profile.csv) | 2 | [smartkitchen-inference-performance.md](../smartkitchen-inference-performance.md) §5 | One 472-image run per thread setting; 15-class ingredient stack; internal set |
| [smartkitchen_cpu_runs.csv](smartkitchen_cpu_runs.csv) | 3 | same §4 | Run A is a separate baseline; B/C is a single uncontrolled pair; load vs warm-inference trade-off |
| [smartkitchen_encoder_cpu_cuda.csv](smartkitchen_encoder_cpu_cuda.csv) | 2 | same §3 | Pure encoder only; preprocessed inputs outside timing; not end-to-end |
| [smartkitchen_04ra_http.csv](smartkitchen_04ra_http.csv) | 5 | same §6 | Real localhost HTTP; CPU float32 shim; dish 3/4 members; n=30 hot requests per scenario; single concurrency |
| [hanlin_test_runs.csv](hanlin_test_runs.csv) | 3 | [hanlin-verification-evidence.md](../hanlin-verification-evidence.md) | Private isolated audit copy; tests not shipped here; patch run is isolated only |

## Column conventions

- **Percentages** are numeric 0–100 (not 0–1), exactly as stated in the docs, e.g. `93.76`.
- **p-values** are 0–1, e.g. `0.0077`; they are **per-image paired tests**, not tests on the set-level F1 difference.
- **n** is the number of images/evaluation units for that row; `160` in ME17 means 160 groups / 154 masks for ECUSTFD class-conditional analysis, not 160 images.
- **F1** rows are 0–1. `0.503` is set-level; `ME16` is the paired per-image p-value.
- **Empty cell** means not reported/not applicable (e.g. CPU peak GPU memory).
- **ms / s / MiB** are units as named; never compare across different timing layers.
- `scope` and `status` columns carry the validity boundary. A row without its scope is not a portable claim.

## Validation

- Row counts and key values are checked by [tests/test_portfolio_integrity.py](../../tests/test_portfolio_integrity.py).
- The source prose documents are the authoritative transcription; if a CSV and prose disagree, the prose and the private audit records prevail. Please open an issue if you find a transcription mismatch.
- The underlying raw logs are private; numbers are not independently reproducible from this repository.
