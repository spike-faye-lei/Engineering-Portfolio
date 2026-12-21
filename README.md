<sub>[中文](README.md) · [English](README_EN.md)</sub>

![Engineering Portfolio — AI systems, built to be verified](screenshots/portfolio-hero.svg)

# Engineering Portfolio · spike-faye-lei

**把 AI 能力做成可验证、可交付的软件。**

我是一名独立开发者与 AI 应用工程师，关注 AI 工程、全栈开发、端侧 AI、模型优化与多模型系统。这个作品集展示的不是一堆概念，而是我在真实项目中做过的关键取舍：模型怎么选、在哪儿跑、如何测、出错时怎么办，以及哪些结论不能说。

所有展示内容都在本仓库内，可直接阅读；不依赖招聘人员访问任何其他私有仓库。**原始源码、模型权重、训练/评估数据、核心算法实现、内部提示词与配置、真实用户记录和凭据均不包含在内。**

> **30 秒摘要** — 两个完整案例：**SmartKitchen / 食光记**（HarmonyOS NEXT + FastAPI + 端侧 ncnn 的 AI 厨房与营养助手；内部验证 93.76%，端侧学生在 PC 上 92.27%，INT8 实测失败后否决并保留负结果）；**Hanlin Console / 翰林控制台**（本地优先的多模型编码指挥台：固定角色合议、串行隔离对决、四档权限、审批、回滚、OpenAI/MCP 边缘）。另附一组面向 DeepSeek Harness 的 HarmonyOS/ArkTS 开发者工具。

## 🎬 作品集走读

[![观看约 75 秒作品集走读视频](demos/demo-poster.png)](demos/engineering-portfolio-walkthrough.mp4)

[▶ 观看/下载走读视频（MP4）](demos/engineering-portfolio-walkthrough.mp4) · [字幕与制作说明](demos/README.md) · [GIF 预览](demos/preview.gif)

这是一段原创的 **工程走读视频**：由已审核的界面截图、原始架构图和排版动画构成，配原创环境音乐与英文屏幕字幕；**不是实时录屏，也没有执行真实模型推理**。视频里的每个数字都与下方证据表及 [benchmarks/](benchmarks/README.md) 中的口径一致。

## 技术栈与关注方向

| 方向 | 在这个作品集里的证据 |
|---|---|
| **AI Engineering / 模型优化** | 多成员集成、蒸馏、内部验证协议、量化失败分析；93.76% / 92.27% / INT8 1/25 的完整口径 |
| **全栈开发** | FastAPI + SQLite + JWT 后端，ArkTS/ArkUI 客户端，权限/审批/文件账本/回滚，SSE 与 OpenAI 兼容边缘 |
| **端侧 AI** | HarmonyOS NEXT 客户端；PC 验证的蒸馏学生；FP32 ncnn 模拟器验收；模型交付与 OTA 签名/代际回滚（实验性） |
| **多 Agent / 多模型系统** | 路由对话、固定角色合议、串行隔离对决、工具循环与人工审批；明确不是自主 planner 或 swarm |
| **软件工程与开发者工具** | 评估口径、隔离副本复跑、负结果保留、路径与权限边界、可审计变更；DSH 插件与构建期一致性检查 |

**实际使用过的技术（仅列作品中有对应证据的）**：Python · JavaScript/TypeScript · ArkTS · SQL；FastAPI · SQLite · JWT；PyTorch · CLIP · DINOv2 · YOLO11L-seg（研究）· MobileNetV3 · ncnn；HarmonyOS NEXT / ArkUI；Node.js 内置测试运行器 · pytest；HTTP/SSE · OpenAI 兼容接口 · MCP stdio/JSON-RPC；Git · Chrome DevTools Protocol（截图/验证工具）。

---

## 精选项目

### 01 · SmartKitchen / 食光记 — 从一张照片，到一顿饭的记录

> **AI 厨房与营养管理应用** · HarmonyOS NEXT 客户端 + FastAPI 后端 + 端侧推理 · 个人毕业设计，独立开发

面向 HarmonyOS NEXT 的本地优先营养助手：拍照识别 → 用户确认食材与份量 → 记录营养与趋势 → 查看报告、菜谱与专注烹饪。端侧使用 **FP32 ncnn**；另有一个在 PC 上验证的 **MobileNetV3‑Large v10 蒸馏学生**。服务端集成与端侧学生走不同路径，各自有独立证据，不混成一个“准确率”。

| Today · 今日 | On-device recognition · 识别与份量确认 | Nutrition history · 营养趋势 |
|---|---|---|
| <img src="screenshots/01-smartkitchen-today.png" width="200" alt="SmartKitchen today screen"> | <img src="screenshots/02-smartkitchen-on-device-recognition.png" width="200" alt="On-device recognition and portion confirmation"> | <img src="screenshots/03-smartkitchen-nutrition-history.png" width="200" alt="Nutrition history screen"> |

<sub>截图来自 HarmonyOS API 24 x86_64 模拟器验收；第三张中的合成账号标签已遮除。不是真机或生产截图。</sub>

| 证据 | 结果 | 必须同框的边界 |
|---|---:|---|
| 25 类菜品 · 4 成员 serving 集成 | **93.76% Top‑1**（2,511 / 2,678） | **内部验证集**，不是通用准确率；第 4 个成员依赖本地 CLIP JIT 缓存 |
| 端侧学生 v10（MobileNetV3‑Large） | **92.27% Top‑1 / 98.66% Top‑3** | 同一 2,678 张内部图，**PC 评估**；不是设备端准确率 |
| 端侧 ncnn · 模拟器演示集 | **24 / 25**；UI 平均 **80 ms** | API 24 x86_64 模拟器；演示集不是准确率；平均含首图、不含首次模型装载；非真机 |
| 真实 ncnn INT8 尝试 | **1 / 25** → 否决并回退 FP32 | 约 4.35 MB 的 PC 量化产物在模拟器输出崩溃；**未部署**，不宣称加速或精度保持 |
| 整餐分割研究（49 张图） | set-level F1 **0.503** vs 3×3 网格 0.364 | 小样本、14 类、逐图配对 p=0.0077；不是生产准确率；权重缺失回退网格 |

**我负责的范围**：产品与交互定义、ArkTS 客户端与 FastAPI 后端整合、模型评估与端侧集成、性能/测试证据、文档与发布边界。开发过程中使用 AI 编码与审查助手；最终决策、整合与验证由本人负责。

**工程亮点**：多成员集成与端侧蒸馏的评估对照；模型交付的 allowlist + 解析路径 containment 与原始 manifest 字节；路径安全 OTA 签名/代际回滚/黑名单（实验性、默认关闭）；客户端账号 epoch/迟到响应守卫；206/206 ArkTS 单测、192 passed + 1 skipped 的后端测试记录；以及未经修饰的负结果。

**深入阅读**：[完整案例（中文）](projects/SmartKitchen/README.md) · [Full case (English)](projects/SmartKitchen/README_EN.md) · [AI 工程](projects/SmartKitchen/docs/ai-engineering.md) · [端云设计](projects/SmartKitchen/docs/edge-cloud-design.md) · [系统架构图](architecture/smartkitchen-system.svg) · [模型决策图](architecture/smartkitchen-ai-decisions.svg) · [基准与负结果](benchmarks/smartkitchen-model-evaluation.md)

---

### 02 · Hanlin Console / 翰林控制台 — 把本地多模型编成可审计的工程流水线

> **本地优先的多模型编码指挥台** · FastAPI + 原生 Web 前端 + 本地模型运行时 · 约 187 项自动化测试的私有审计副本

Hanlin Console 不是一个“会自己写代码的 Agent 平台”。它把一组本地 LLM 组织成三种**固定工作模式**：路由对话（带工具循环与审批）、固定角色**合议**（初稿 → 验收评审 → 条件对抗复核 → 定向修复）、以及串行隔离的**两候选对决**（盲评、adopt/discard、冲突 409）。工具执行、文件修改和协议边缘都经过权限与审计层。

![Hanlin Console 合成演示截图](screenshots/07-hanlin-console-synthetic-demo.png)

<sub>界面图来自隔离副本 + 本地桩模型注册 + 5 条合成会话，带 `合成演示数据 · SYNTHETIC DEMO` 水印；未执行真实模型推理。</sub>

| 维度 | 实际状态 |
|---|---|
| 权限与审批 | 只读 / 计划 / 逐次询问 / 自动四档；硬阻断优先；审批、超时、拒绝、取消；**应用层**边界，不是 OS 沙箱 |
| 多模型编排 | 路由 + 有界工具循环；固定角色合议；串行候选 + detached worktree；**没有并行开发或自动合并** |
| 审计与恢复 | 写入前备份、语法校验失败回滚、diff/文件账本、P6 回归；重启不保留待审批 |
| 协议边缘 | OpenAI 兼容 `/v1`（SSE、tool calling、取消、并发闸，15 项测试）；外部 stdio MCP client（20 项测试）；6 工具 MCP server（协议 smoke） |
| 测试证据 | 收集 **187**；预期模型目录环境 **186 passed + 1 skipped**；默认环境 **185 passed + 1 failed + 1 skipped**（失败为硬编码旧模型盘路径）；复跑只在私有审计副本，本仓库不含测试夹具 |
| 诚实边界 | 独立代码审查是 **LLM-as-judge**，不是静态分析、人工审查或外部安全审计；缺第二模型家族时跳过对抗；真实 GPU/Ollama、真实 DSH 宿主与 E2E 未复跑；远程 CI 未验证 |

**工程亮点**：工具循环与权限边界；硬阻断先于任何信任档位；文件级回滚和审计账本；无 GPU 的 fake‑Ollama / fake‑MCP 集成测试；串行隔离而非伪并行；以及把“不做什么”写进产品与文档。

**深入阅读**：[完整案例（中文）](projects/Multi-Agent/README.md) · [Full case (English)](projects/Multi-Agent/README_EN.md) · [安全边界](projects/Multi-Agent/docs/safety-and-permissions.md) · [编排说明](projects/Multi-Agent/docs/orchestration.md) · [系统架构图](architecture/hanlin-console-system.svg) · [验证证据](benchmarks/hanlin-verification-evidence.md)

---

### 03 · 开发者工具与 DSH 生态

![Developer tooling: DSH plugins](architecture/other-projects.svg)

- **dsh-harmonyos-arkts** — 面向 DeepSeek Harness 的 HarmonyOS NEXT / ArkTS 开发与审查插件：2 个技能、15 份参考文档、18 个 eval 用例；侧边栏面板在构建时从真实技能文件生成，`build-client.mjs --check` 用于防止面板数据与知识基线漂移。公开版采用 CC BY‑NC 4.0，非华为官方产品。审计快照中无正式测试套件；知识时效性是维护风险。
- **dsh-draft-counter** — 一个很小的 DSH Web 插件：在输入框工具栏实时显示草稿的 Unicode 码点计数，点击切换字符/行数，悬停显示行/段统计，使用主题 token 与中英 locale。8 个文件、约 6.9 KB；无独立测试/许可证声明，作为工具广度展示，不作为核心能力主张。

**深入阅读**：[Other-Projects](projects/Other-Projects/README.md)

---

## 架构：一条共享的交付脊柱

![Portfolio architecture — three project families, one shared engineering spine](architecture/portfolio-overview.svg)

三个项目共享同一套工程方法，而不是三套互不相关的展示材料：

- **先定契约** — 在功能之前定义输入、状态和边界：类型化的 recognizer contract、权限决策表、SSE wire format、原始 manifest 字节。
- **保留来源** — 模型交付返回未重序列化的原始 manifest，避免签名/SHA 作用域被改变；评估数据始终带集合、版本和日期。
- **显式恢复** — 坏代际回滚、写入前备份、失败时回退到可信状态；不能恢复的副作用不假装可回滚。
- **结论带边界** — “内部验证”“PC 口径”“模拟器”“不是生产”“未部署”与数字同框。负结果和退役数字留在记录里。

所有图都是为本作品集原创或用已审核项目图重新整理；不含外部脚本、嵌入字体或私有实现。详见 [architecture/README.md](architecture/README.md)。

## 证据与性能：数字、口径、以及没做成的事

完整表格与可读数据在 [benchmarks/README.md](benchmarks/README.md) 与 [benchmarks/data/](benchmarks/data/README.md)。这里放最能说明工程判断力的几组真实记录。

### 模型质量与边界

| 项目 | 结果 | 边界 |
|---|---:|---|
| 25 类菜品 · 4 成员集成 | **93.76% Top‑1**（2,511/2,678） | 内部验证；4 成员依赖本地缓存；非通用准确率 |
| 端侧学生 v10 | **92.27% Top‑1 / 98.66% Top‑3** | 同一 2,678 张内部图，PC 评估；设备端未对拍 |
| 整餐分割（49 图） | F1 **0.503** vs 网格 0.364 | 小样本研究；逐图配对 p=0.0077；最优消融 0.532 未默认；非生产准确率 |
| 克重标定（ECUSTFD） | 类内平均 MAPE **12.0%** | 仅 18 个 n≥4 类别；跨类 88–90%；服务仍用面积占比×假设总重，未接标定 |
| 合成压力集（270 张） | Top‑1 **64.81%** | 明确作为 domain-shift 负信号，不作头条准确率 |
| TinyCNN 板端研究 | FP32 74.26%；PTQ 仿真 74.44%；QAT 73.52% 弃用 | 4 类粗分、PC 仿真；板卡未到货、未烧录、未运行 |

### 性能优化：哪些成立，哪些没有

| 实验 / 变更 | 观察 | 工程判断 |
|---|---|---|
| **CPU 线程数**（472 张内部图，15 类栈；每个配置一次运行） | 4 线程 mean **160.41 ms** / P95 218.74 ms；24 线程 mean **207.95 ms** / P95 239.74 ms；mean 低 **22.9%**；但加载 10.46 s vs 8.03 s | 线程过度订阅的 profiling 线索；**不是已调优的生产设置**；Top‑1 465/472 仅属此内部集 |
| **CLIP 权重只读一次**（30 张 CPU 运行 B/C） | 加载 85.10 s → **65.52 s**；热推理 mean 258.47 → **272.89 ms**（变慢）；逐样本预测一致 | 加载时间下降，但没有证据表明推理变快；未当成“性能优化成果”宣传 |
| **纯 CLIP 编码器 CPU vs CUDA**（15 张） | 热均值 69.33 ms → **5.65 ms**；CUDA 首次 389.41 ms；cosine 0.999648 | 编码器级对照；不含预处理/集成/HTTP；未改变生产调度，不能外推为端到端加速 |
| **本机真实 HTTP 基线**（04R‑A，5 场景，每场景 n=30） | 服务端 mean 4.0–597.5 ms；P95 7.1–638.0 ms；冷启动 16.42/16.17 s | CPU float32 垫片、家常菜 3/4 成员、每场景 1 图、单并发；非原生/生产性能 |
| **真实 INT8 端侧尝试** | 4.35 MB 量化产物；模拟器 **1/25**；回退 FP32 后 24/25 | 失败即移除资产；不宣称 INT8 加速或精度保持。这个负结果比“看起来能压到 4 MB”更重要 |

**真正进入产品路径的工程改进**：模型交付的路径安全与原始字节保真、坏代际/黑名单回滚、显式降级状态、账号 epoch 与迟到响应丢弃、上传/解压边界、日志脱敏、以及拒绝未经验证的优化。详细口径见 [inference-performance.md](benchmarks/smartkitchen-inference-performance.md)；原始整理数据见 [benchmarks/data/](benchmarks/data/README.md)。

## 精选代码

面向招聘方的代码样例是**独立改写的示教实现**，不是原项目生产源码，也不足以复刻完整系统。五个模块覆盖权限、状态、模型交付和协议边缘：

| 样例 | 展示的判断 |
|---|---|
| [`model_delivery.py`](code-samples/smartkitchen/backend/model_delivery.py) | 严格名称 allowlist、解析符号链接后的 path containment、原始 manifest 字节、大小上限 |
| [`recognizer_contract.py`](code-samples/smartkitchen/inference/recognizer_contract.py) | 类型化推理契约、置信度边界、显式降级状态而不是静默默认值 |
| [`request_guard.mjs`](code-samples/smartkitchen/client/request_guard.mjs) | 账号/作用域 epoch 与 latest-request guard，阻止迟到响应覆盖当前 UI |
| [`approval_policy.py`](code-samples/hanlin/approval_policy.py) | 四档权限的显式决策表；硬阻断先于自动/审批；审批不同于预览/拒绝 |
| [`openai_sse.py`](code-samples/hanlin/openai_sse.py) | OpenAI 风格 SSE wire format：delta、工具参数 JSON 字符串、终态 chunk 与 `[DONE]`；Unicode 安全 |

```python
# 摘自 code-samples/hanlin/approval_policy.py：顺序本身就是安全设计。
if request.hard_block:
    return Decision.DENY
if request.kind is ActionKind.READ:
    return Decision.ALLOW
if tier is PermissionTier.READ_ONLY:
    return Decision.DENY
if tier is PermissionTier.PLAN:
    return Decision.PREVIEW
if tier is PermissionTier.ASK:
    return Decision.ALLOW if request.approved else Decision.ASK
```

运行全部样例（Python 3.11+ / Node.js 18+；无网络、无模型、无 API key）：

```bash
python -B -m pytest code-samples/smartkitchen/backend/test_model_delivery.py \
  code-samples/smartkitchen/inference/test_recognizer_contract.py \
  code-samples/hanlin/test_approval_policy.py code-samples/hanlin/test_openai_sse.py -q
node --test code-samples/smartkitchen/client/request_guard.test.mjs
```

当前结果：Python **58 passed, 1 skipped**（跳过项为 Windows 不允许创建符号链接）；Node **6 passed**。测试只依赖标准库 + pytest / Node 内置测试；每个样例的边界与省略项见 [code-samples/README.md](code-samples/README.md)。

## 工作方式

1. **证据先于结论** — 每个数字带数据集、硬件/环境、样本量、版本与限制；负结果不删，退役数字不用。  
2. **边界是设计的一部分** — 本地优先、审批、回滚、最小权限、路径限制、凭据不进仓库。  
3. **先定义失败状态** — 识别器可不返回、模型可缺失、网络可超时；系统都必须给出显式降级，而不是静默假成功。  
4. **为下一位读者写** — 可复跑的样例、可核对的 CSV、能说明省略了什么；不把框架或 AI 助手的能力写成个人成果。  
5. **AI 是工具** — 实现与审查中使用了 AI 编码助手；架构选择、最终整合与验证责任由本人承担。

## 边界与未宣称

- 本仓库是**作品集**，不是完整源码、可运行产品、模型权重或数据发布；不提供复刻完整系统的路径。  
- **没有生产 SLA、真实手机准确率、真实手机延迟、并发 QPS、第三方独立复现或安全认证**。HarmonyOS 证据来自 API 24 x86_64 模拟器。  
- Hanlin Console 的测试来自私有隔离审计副本；**本仓库无法直接复跑 187 项**。默认环境 185 passed / 1 failed / 1 skipped，失败为环境硬编码路径，后经可移植测试修复；远程 CI 未验证。  
- 没有通用自主 planner、Agent 群聊/swarm 或并行开发；没有 OS 沙箱；生图、IM bridge、step cache 等实验不计入核心能力。  
- 原始项目仍有独立的源码/历史清理与权限事项；本仓库仅包含经过白名单筛选和审查的内容。  
- 第三方名称与商标归各自权利人；参见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。本仓库为**保留全部权利**的作品集材料，不是开源许可证；参见 [COPYRIGHT.md](COPYRIGHT.md)。

## 联系

- 欢迎在 GitHub 上通过 **Issues** 联系：[spike-faye-lei](https://github.com/spike-faye-lei)。本仓库的 Issues 可用于招聘交流、项目提问或技术讨论。  
- 不公开私人邮箱；如需进一步沟通，可先通过 GitHub 建立联系。  
- 开放方向：**AI 应用工程 / 全栈开发 / 端侧 AI / 模型评估与优化 / 多模型系统工程**。

<sub>© 2026 spike-faye-lei. Portfolio text, diagrams, video and code samples are original unless attributed. See [COPYRIGHT.md](COPYRIGHT.md). Last updated 2026-12-21. · github.com/spike-faye-lei/Engineering-Portfolio</sub>
