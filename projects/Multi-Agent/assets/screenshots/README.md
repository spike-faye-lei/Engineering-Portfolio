# Screenshot Provenance / 截图来源与边界

`hanlin-console-synthetic-demo.png` is a UI capture of the actual Hanlin Console frontend served by an **isolated local copy** of the application on 2026-12-21. It is a design/interface illustration with **synthetic demo data**, not a record of real work.

本图是 2026-12-21 对**隔离副本**中真实 Hanlin Console 前端界面的截图，使用**合成演示数据**，不是真实任务记录或生产运行结果。

## What was synthetic / 合成内容

- Five session titles in the sidebar were inserted into a fresh data directory. No existing `tasks.db`, task history, outputs, backups, or user configuration was copied or shown.
- The model registry indicator was served by a local stub (three demo model entries) so the UI could render its normal state. **No Ollama model was loaded and no model inference, tool call, or task execution was performed.**
- The screenshot was captured through headless Chrome at 1440×900 from a temporary Chrome profile, then a visible `合成演示数据 · SYNTHETIC DEMO` badge was added at bottom-left and the PNG was re-encoded without EXIF/XMP/text metadata. The badge is an explicit synthetic-data overlay, not part of the product UI.

## What is real / 真实部分

- The layout, controls, typography, colors, and copy come from the actual Hanlin Console frontend, running against the app's own backend in a clean data directory.
- The top-bar hardware indicator reflects the capture host's telemetry; it is not a benchmark claim.

## What this image does not show / 不表示

- No real task content, conversation, tool output, file path, API key, API relay address, model provider account, or private project context.
- No model quality, latency, cost, or end-to-end orchestration result. Those require the separate verification evidence described in [`benchmarks/verification-evidence.md`](../../benchmarks/verification-evidence.md).
- The screenshot is not a substitute for a runnable demo: this portfolio intentionally publishes no execution endpoint, tool adapter, or backend service.

## Reproducibility / 复现边界

The synthetic data directory, stub model service, and capture scripts were temporary and are not included in this repository. The screenshot is supporting UI evidence, not a reproducible production artifact.
