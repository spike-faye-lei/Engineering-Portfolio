# Screenshots / 截图

All images are static evidence images from the author's own applications. They contain no real names, emails, accounts, local paths, IP addresses or real user records. PNG metadata has been stripped; files are re-encoded copies of the approved screenshots.

所有图片均来自作者自己的应用，是静态证据图；不含真实姓名、邮箱、账号、本机路径、IP 地址或真实用户记录。PNG 元数据已去除。

| File | What it shows | Source and scope |
|---|---|---|
| [`portfolio-hero.svg`](portfolio-hero.svg) | Original portfolio banner — AI systems, built to be verified | Original vector artwork for this portfolio |
| [`01-smartkitchen-today.png`](01-smartkitchen-today.png) | SmartKitchen “Today” dashboard after a recorded meal | HarmonyOS API 24 **x86_64 emulator** verification; 280×620 |
| [`02-smartkitchen-on-device-recognition.png`](02-smartkitchen-on-device-recognition.png) | On-device dish recognition and portion-confirmation sheet | Emulator verification; demo/QA image, not a real-phone claim |
| [`03-smartkitchen-nutrition-history.png`](03-smartkitchen-nutrition-history.png) | Nutrition history / weekly trend view | Emulator verification; the synthetic account label was masked; synthetic test data |
| [`04-smartkitchen-guided-cooking.png`](04-smartkitchen-guided-cooking.png) | Guided recipe steps | Emulator verification; synthetic/QA recipe content |
| [`05-smartkitchen-cooking-timer.png`](05-smartkitchen-cooking-timer.png) | Focused cooking timer state | Emulator verification |
| [`06-smartkitchen-ncnn-emulator-panel.png`](06-smartkitchen-ncnn-emulator-panel.png) | ncnn model-lab panel: 24/25 on the 25-image demo set, UI average 80 ms, and benchmark context | Approved 224×496 copy of the emulator evidence image; **demo set is not accuracy**; INT8 not shown because it was rejected and removed |
| [`07-hanlin-console-synthetic-demo.png`](07-hanlin-console-synthetic-demo.png) | Hanlin Console overview UI | Isolated copy + local stub model registry + 5 synthetic sessions; watermarked `合成演示数据 · SYNTHETIC DEMO`; no real inference; 1440×900 |

**Notes on two QA images / 两张 QA 图说明:**

- `06-smartkitchen-ncnn-emulator-panel.png` is a re-encoded copy of the emulator evidence panel. Its in-app label reads “平均耗时（含首张加载）”. Per the project's original benchmark note, the 25-image UI average includes the first image and excludes the one-time **model loading** step; it was not independently instrumented. The panel is an emulator demo-set record, not an accuracy or retail-phone latency claim.
- `04-guided-cooking.png` and `05-cooking-timer.png` are independent QA states captured during verification, not one continuous recipe walkthrough. The recipe name and step ingredients in `04`, and the transient toast overlaying the timer in `05`, reflect synthetic/QA content; they are not product-accuracy evidence.

## What the images do and do not establish / 图片能证明与不能证明

- They show real UI states of the applications captured during verification/QA. They are **not** retail-phone screenshots, production telemetry, or proof of model accuracy/latency.
- SmartKitchen images come from the x86_64 emulator and are used to illustrate interaction states; performance and accuracy claims live only in [benchmarks/](../benchmarks/README.md) with their scope.
- The Hanlin image is explicitly synthetic (watermark, stub registry, synthetic titles). It does not show real task history, real credentials or model output.
- No screenshots show real user data, real accounts, private repositories, internal service addresses, keys or local file paths.
- Image text rendered in third-party fonts/icons is described in [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md); no font/icon files are bundled.

## Integrity / 完整性

The top-level test suite verifies PNG chunk whitelists (only `IHDR`, `IDAT`, `IEND` and similar structural chunks allowed), dimensions, SVG active-content checks, and the required screenshot list. See [tests/test_portfolio_integrity.py](../tests/test_portfolio_integrity.py).
