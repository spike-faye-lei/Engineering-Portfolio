# Third-Party Notices / 第三方与上游说明

This portfolio is an independent showcase. It does **not** redistribute third-party source code, model weights, datasets, font files, icon files, runtime databases or credentials. The names below describe compatibility, context and attribution only; all trademarks belong to their owners and no endorsement is implied.

本作品集为独立展示材料，**不分发**任何第三方源码、模型权重、数据集、字体文件、图标文件、运行数据库或凭据。以下名称仅用于说明兼容性、上下文与署名；所有商标归各自权利人所有，不构成背书。

## Referenced in SmartKitchen / SmartKitchen 相关引用

| Component / 组件 | Role / 用途 | Upstream terms / 上游许可 | Redistributed here? / 是否随附 |
|---|---|---|---|
| ncnn (Tencent) | On-device neural-network inference runtime / 端侧推理运行时 | BSD-3-Clause | No source or binaries |
| LLVM libomp | ncnn thread runtime dependency / ncnn 线程运行库 | Apache-2.0 WITH LLVM-exception | No binary |
| HarmonyOS / ArkTS / ArkUI (Huawei) | Client OS, language, UI framework / 客户端系统、语言与 UI | Huawei developer terms | No SDK or platform code |
| PyTorch / torchvision | Training, evaluation, server inference / 训练、评估与推理 | BSD-style / BSD-3-Clause | No framework or weights |
| OpenAI CLIP | Vision-language backbone in the research stack / 研究栈视觉-语言骨干 | MIT (code); weight terms apply | No code or weights |
| DINOv2 (Meta) | Visual feature extractor in the research stack / 研究栈特征模型 | Upstream model/repository terms | No code or weights |
| YOLO / Ultralytics | Segmentation research / 整餐分割研究 | AGPL-3.0 and commercial terms (upstream) | No code or weights; research results only |
| FastAPI / Uvicorn / Pydantic | Backend API framework and server / 后端框架 | MIT / BSD-3-Clause / MIT | No code |
| SQLite | Local embedded database / 本地数据库 | Public domain | No database |
| Inter (Rasmus Andersson) | UI typeface shown in screenshots / 截图中的界面字体 | SIL OFL 1.1 | Font file not included; rendered only |
| Font Awesome Free | Icon glyphs shown in app UI / 界面图标 | CC BY 4.0 icons, OFL 1.1 fonts, MIT code | No source or font files |
| MediaPipe / DeepFace | Optional face-auth dependencies in the private project / 私有项目可选依赖 | Apache-2.0 / MIT (upstream) | Not included; outside portfolio scope |
| CountBot (reference) | Design reference for an identity module in the private project / 私有项目参考 | MIT (upstream) | No code or assets |
| Datasets (Fruits 360, Food-11, Common Food Items, CNFOOD-241, FoodSeg103, Food-101, ECUSTFD etc.) | Research evaluation sources / 研究评估数据来源 | Each dataset's own terms | No raw data, samples or annotations |
| DeepSeek API | Optional AI dietitian provider in the private project / 可选 AI 营养师服务 | Provider terms | No credentials, prompts or service responses |

## Referenced in Hanlin Console / Hanlin Console 相关引用

| Component / 项目 | Relation / 关系 | Terms / 许可 | Redistributed? |
|---|---|---|---|
| Hanlin Console / 翰林控制台（original project） | Original project from which this case study is derived | MIT (original repository); pseudonymous copyright line | No original source/assets copied; summary is independent and all-rights-reserved |
| FastAPI, Uvicorn, Pydantic | Local HTTP/WebSocket API, validation | MIT / BSD-3-Clause / MIT | No code |
| Python, SQLite | Runtime and local database | PSF License / public domain | No binaries or DB |
| pywebview, PyInstaller | Optional desktop shell and packaging | BSD-3-Clause / GPL-2.0-with-exception (PyInstaller) | Not included |
| Pillow, websockets | Optional image/WebSocket dependencies | HPND / MIT | Not included |
| pytest, httpx, coverage tooling | Test/quality tooling | MIT / BSD-3-Clause / Apache-2.0 (as applicable) | Not included |
| Ollama | Local model runtime | MIT | Not included; no models bundled |
| OpenAI-compatible APIs | Protocol compatibility target / optional guest | Provider terms | No credentials, endpoints, SDK or service data |
| MCP (Model Context Protocol) | Stdio tool protocol at the edge | Upstream specification/project terms | No SDK/implementation copied |
| DSH (DeepSeek Harness) | External host/client ecosystem referenced for plugin/protocol integration | Upstream terms apply | No DSH code or configuration; conceptual integration only |
| Node.js, Chromium/Chrome | JS runtime; capture tooling for the synthetic UI demo | MIT / BSD-style | Not included |
| Capacitor | Mobile wrapper referenced in the original tree | MIT | Not included or evaluated |
| ComfyUI / Qwen-Image | Optional local image-generation dependency in the original project | GPL-3.0 / Qwen license terms apply | Not included or exercised |
| Claude / Anthropic / Codex and other names | Referenced only as general interaction-design inspiration in the original notes | Trademarks of their owners | No logos, fonts, screenshots or proprietary assets; no affiliation |

## Referenced in Other-Projects / 其他项目相关引用

| Component | Relation | Terms | Redistributed? |
|---|---|---|---|
| DeepSeek Harness (DSH) | Host ecosystem for the HarmonyOS/ArkTS plugin and the draft-counter plugin | Upstream terms apply | No DSH source bundled; these are independently authored plugins |
| dsh-harmonyos-arkts | Public plugin summarised here | **CC BY‑NC 4.0** (original plugin) | No plugin source copied; this portfolio is all-rights-reserved |
| HarmonyOS / ArkTS / ArkUI (Huawei) | Knowledge domain of the plugin | Huawei developer terms | No SDK or platform code; not an official Huawei product |
| dsh-draft-counter | Personal micro-plugin summarised here | No explicit licence statement at audit time | No plugin source copied |

## Video, typography and media / 视频、字体与媒体

- The walkthrough video, poster, GIF and diagrams were created for this portfolio from original code plus the author's own screenshots and earlier original diagrams. No third-party music, stock footage, voice samples or template footage is used. Ambient audio is synthetically generated for this video.
- SVG text and the video reference system fonts (Georgia, Segoe UI, Consolas, Microsoft YaHei) at render time. Font files are not redistributed; rendered pixels may show their shapes. GitHub's rendering environment may substitute fonts.
- FFmpeg, Python, Pillow and NumPy were used as local production/encoding tools and are not redistributed. FFmpeg is a trademark of its respective owner; applicable upstream licences apply to the tools themselves.

## Upstream inspiration and originality / 上游借鉴说明

- The original Hanlin Console working notes acknowledge general ideas from DeepSeek Harness (MCP/plugin patterns), aider-style edit blocks, cc-haha image/resume ideas and Claude/Codex interaction design. A concept or interaction pattern is not copied code; before republishing the original source, the owner should verify whether any implementation is a direct adaptation and retain the applicable upstream licence/attribution.
- **This portfolio does not include those implementation files.** The code samples are independently written sketches (permission table, SSE wire formatter, path delivery and related examples). The diagrams, video and summaries are original work.
- The synthetic UI screenshot is a capture of the project's own interface in an isolated environment; it is not from Anthropic, OpenAI or any third-party product. Third-party design notes from the original repository are not reproduced.

## Data / media / model assets

No datasets, model weights, training data, generated images with workflow metadata, real task transcripts, user avatars, icon files or font files are redistributed. The Hanlin screenshot contains synthetic sessions only; SmartKitchen screenshots show a synthetic test account whose label was removed in the history screenshot.

If you are a rights holder and believe an attribution is missing or incorrect, please open a minimal GitHub contact request via `spike-faye-lei` without sensitive details. See [COPYRIGHT.md](COPYRIGHT.md) and [SECURITY.md](SECURITY.md).
