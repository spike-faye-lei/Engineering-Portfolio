# Third-Party Notices / 第三方组件说明

This portfolio does not redistribute third-party source code, model weights, font files, or datasets. The list below records components referenced by the project or rendered inside screenshots, so that attribution and license boundaries are clear. All names and trademarks belong to their respective owners.

本展示仓库**不分发**任何第三方源码、模型权重、字体文件或数据集。下表记录项目引用或在截图中呈现的组件，用于说明署名与许可边界。所有名称与商标归各自权利人所有。

| Component / 组件 | Role / 用途 | Upstream license / 上游许可 | Redistributed here? / 本仓库是否分发 |
|---|---|---|---|
| ncnn (Tencent) | On-device neural-network inference runtime / 端侧推理运行时 | BSD-3-Clause | No source or binaries included. |
| LLVM libomp | Multithread runtime dependency of ncnn builds / ncnn 多线程运行库 | Apache-2.0 WITH LLVM-exception | No binary included. |
| HarmonyOS / ArkTS / ArkUI (Huawei) | Client OS, language, and UI framework / 客户端系统、语言与 UI 框架 | Huawei developer terms | No SDK or platform code included. |
| PyTorch / torchvision | Model training, evaluation and server inference / 训练、评估与服务端推理 | BSD-style / BSD-3-Clause | No framework code or weights included. |
| OpenAI CLIP | Vision-language backbone used in the research stack / 研究栈中的视觉-语言骨干 | MIT (code); upstream weight terms apply | No code or weights included. |
| DINOv2 (Meta) | Visual feature extractor used in the research stack / 研究栈中的视觉特征模型 | Upstream model/repository terms apply | No code or weights included. |
| YOLO / Ultralytics | Segmentation experiments / 整餐分割研究实验 | AGPL-3.0 and commercial terms (upstream) | No code or weights included; research results only. |
| FastAPI / Uvicorn / Pydantic | Backend API framework and server / 后端 API 与服务器 | MIT / BSD-3-Clause / MIT | No code included. |
| SQLite | Local embedded database / 本地嵌入式数据库 | Public domain | No database included. |
| Inter (Rasmus Andersson) | UI typeface shown in app screenshots / 截图中的界面字体 | SIL Open Font License 1.1 | Font file not included; rendered in screenshots only. |
| Font Awesome Free | Icon glyphs shown in app UI / 界面图标 | CC BY 4.0 (icons), OFL 1.1 (fonts), MIT (code) | No icon source or font files included. |
| MediaPipe / DeepFace | Optional face-auth dependencies in the private project / 私有项目可选人脸依赖 | Apache-2.0 / MIT (upstream) | Not included; not part of this portfolio's scope. |
| CountBot (reference) | Design reference for an identity module in the private project / 私有项目身份模块参考 | MIT (upstream) | No code or assets included. |
| Datasets (Fruits 360, Food-11, Common Food Items, CNFOOD-241, FoodSeg103, Food-101, ECUSTFD, etc.) | Research evaluation sources / 研究评估数据来源 | Each dataset's own terms | No raw data, extracted samples, or annotations included. |
| DeepSeek API | Optional AI dietitian provider configured by the operator / 可选 AI 营养师服务 | Provider terms | No credentials, prompts, or service responses included. |

## Notes / 说明

- Model and dataset names are included only to make the evaluation context understandable; this is not a grant of rights and not an assertion that any third-party asset may be redistributed.
- Screenshots depict the author's own application interface. They may render open-licensed fonts/icons and AI-generated in-app artwork; those elements are not separately redistributed as assets.
- The private project's own license terms (where applicable) are unaffected by this portfolio's all-rights-reserved notice. See [COPYRIGHT.md](COPYRIGHT.md).
- If you are a rights holder and believe a reference or screenshot exceeds fair use or your terms, please open a minimal GitHub contact request via `spike-faye-lei`.
