# Screenshot Provenance / 截图来源与边界

All images in this directory are small, re-encoded copies of screenshots captured from the **HarmonyOS API 24 x86_64 emulator** during the project's 2026-12-20/21 UI verification. They are illustrative UI evidence, **not** screenshots from a retail phone or a production deployment.

本目录图片均来自 **HarmonyOS API 24 x86_64 模拟器**的 2026-12-20/21 界面验收，经过尺寸与元数据清理后使用。它们是界面证据，**不是**真实零售手机或生产环境截图。

| File | Screen | Notes / 脱敏与边界 |
|---|---|---|
| `01-today.png` | Today / home, guest sample state | Built-in guest/sample content; no account or personal history. |
| `02-on-device-recognition.png` | Portion confirmation after recognition | Guest sample image; on-device result is shown as a UI state. It does **not** establish device-level accuracy. |
| `03-nutrition-history.png` | Weekly nutrition history and records | Synthetic test account and synthetic meal records. The small test-account label in the header has been removed. |
| `04-guided-cooking.png` | Recipe detail / cooking entry | Built-in recipe content and generated recipe artwork. |
| `05-cooking-timer.png` | Step-by-step cooking focus mode | Built-in recipe content; captured in a local emulator. |

## What these images do not show / 这些图片不表示

- No real user account, face image, phone number, notification, server address, device serial, API key, or local file path is intentionally shown.
- They do not demonstrate real-phone camera, TTS, low-memory behavior, or production performance.
- The 24/25 offline demo-set result (and the rejected INT8 attempt) is documented in [`benchmarks/inference-performance.md`](../../benchmarks/inference-performance.md) and [`benchmarks/evidence/ncnn-emulator-panel.png`](../../benchmarks/evidence/ncnn-emulator-panel.png); it is **not** a generalization-accuracy claim.
- Files were normalised/re-encoded as RGB PNG with no EXIF/XMP/text metadata. The 280×620 source resolution is preserved; no upscaling or synthetic content was added except the removal of the synthetic-account label in `03-nutrition-history.png`.

## Reproduction boundary / 复现边界

The original screen evidence lives in a private local evidence archive and is not redistributed. This portfolio does not include the app, its weights, the emulator image, or the fixture database. A reader cannot reproduce these screens from this repository alone; they are supporting illustrations for the accompanying written evidence.
