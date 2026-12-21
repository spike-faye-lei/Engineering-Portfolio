# Third-Party Notices / 第三方与上游说明

This portfolio is an independent showcase. It does **not** redistribute the Hanlin Console source tree, third-party code, model weights, fonts, icons, runtime data or credentials. Names below are used only to describe compatibility and attribution; all trademarks belong to their owners and no endorsement is implied.

本展示仓库为独立作品集材料，**不再分发**翰林控制台源码、第三方代码、模型权重、字体、图标、运行数据或凭证。以下名称仅用于说明兼容性、来源与署名；所有商标归其权利人所有，不构成背书关系。

| Component / 名称 | Role in the project / 关系 | License / terms | Redistributed here? |
|---|---|---|---|
| Hanlin Console / 翰林控制台（original project） | The original project from which this case study is derived | MIT (original repository); copyright line is a pseudonym | No source or original assets are copied here. The showcase is independent and all-rights-reserved. |
| FastAPI, Uvicorn, Pydantic | Local HTTP/WebSocket API and validation | MIT / BSD-3-Clause / MIT | No code included |
| Python, SQLite | Runtime and local database | PSF License / public domain | No binaries or database included |
| pywebview, PyInstaller | Optional desktop shell and packaging | BSD-3-Clause / GPL-2.0-with-exception (PyInstaller) | Not included; not distributed |
| Pillow, websockets | Optional image and WebSocket dependencies | HPND / MIT | Not included |
| pytest, httpx, coverage tooling | Test and quality tooling | MIT / BSD-3-Clause / Apache-2.0 (as applicable) | Not included |
| Ollama | Local model runtime | MIT | Not included; no models bundled |
| OpenAI-compatible APIs | Protocol compatibility target / optional guest | Provider terms apply | No credentials, endpoints, SDK or service data included |
| MCP (Model Context Protocol) | Stdio tool protocol used at the edge | Upstream specification/project terms apply | No SDK or implementation copied; conceptual description only |
| DSH (DeepSeek Harness) | External host/client ecosystem referenced for protocol integration | Upstream terms apply | No DSH code or configuration included; design inspiration is acknowledged at a conceptual level only |
| Node.js, Chromium/Chrome (capture tooling) | JS runtime; headless browser used to capture the synthetic UI demo | MIT / BSD-style | Not included |
| Capacitor | Mobile wrapper referenced in the original tree | MIT | Not included or evaluated in this portfolio |
| ComfyUI / Qwen-Image | Optional local image-generation dependency in the original project | GPL-3.0 / Qwen license terms apply | Not included or exercised; experimental only |
| Claude / Anthropic / Codex and other product names | Referenced only as general design/interaction inspiration in the original working notes | Trademarks of their owners | No logos, fonts, screenshots or proprietary assets used; no affiliation or endorsement claimed |

## Upstream inspiration and originality / 上游借鉴说明

- The original project's notes acknowledge ideas from DeepSeek Harness (MCP/plugin patterns), aider-style edit blocks, cc-haha image/resume ideas and general Claude/Codex interaction design. A concept or interaction pattern is not copied code; however, before republishing the original source, the owner should verify whether any implementation is a direct adaptation and retain the applicable upstream license/attribution.
- **This showcase does not include any of those implementation files.** The two code samples are independently written sketches (a permission table and an SSE wire-format formatter). The diagrams and text are original work for this portfolio.
- The synthetic UI screenshot is a capture of the project's own interface in an isolated environment; it is not from Anthropic, OpenAI or any third-party product. The original repository's design notes that reference third-party design tokens are intentionally not reproduced.

## Data / media / model assets

No datasets, model weights, generated images (including PNG workflow metadata), real task transcripts, user avatars, icons or font files are redistributed. The screenshot contains synthetic session titles and no real content.

If you are a rights holder and believe an attribution is missing or incorrect, please open a minimal contact request via GitHub account `spike-faye-lei` without sensitive details. See [COPYRIGHT.md](COPYRIGHT.md) and [SECURITY.md](SECURITY.md).
