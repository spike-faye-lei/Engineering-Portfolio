# SmartKitchen · 食光记

**面向 HarmonyOS NEXT 的 AI 厨房与营养管理应用** — ArkTS 客户端、FastAPI 后端、端侧 ncnn 推理，以及一套以证据为中心的模型评估与发布工程实践。

[简体中文](README.md) · [English](README_EN.md) · [技术总览](docs/technical-overview.md) · [AI 工程](docs/ai-engineering.md) · [端云设计](docs/edge-cloud-design.md) · [项目状态](docs/project-status.md) · [安全声明](SECURITY.md)

> **作品集版说明（Portfolio edition）**  
> 本仓库是面向求职展示的**脱敏工程案例**，不是产品源码仓库，也不包含完整系统。完整源码、模型权重、训练与评估数据、核心训练/压缩实现、内部 Prompt 与真实用户数据均不在此仓库。`code-samples/` 是独立改写的示教示例。所有指标均附测试口径与局限；快照日期 **2026-12-21**。
>
> **重要边界：** 所有“端侧/设备端”证据来自 **HarmonyOS API 24 x86_64 模拟器**，不是真实手机；INT8 尝试失败并已移除，**没有部署**；开发板未到货，**没有硬件运行**；OTA 仍为实验性、默认关闭。

## 30 秒概览

SmartKitchen 探索的是“拍一张照片，把一顿饭记清楚”的完整体验：识别食材或家常菜 → 用户确认名称与份量 → 估算营养 → 写入饮食记录 → 查看趋势/报告，并在没有网络时继续使用端侧识别与菜谱/烹饪引导。它首先是一个**本地优先、可降级、可验证**的消费级健康工具，而不是一个宣称通用识别准确率的模型 Demo。

我的工作覆盖产品定义、AI 模型集成与评估、FastAPI 后端、HarmonyOS NEXT 客户端、测试和发布工程。这个作品集重点展示三件事：**如何在端侧约束下做 AI 工程取舍**、**如何把模型指标变成可信的评估证据**、**如何用负结果和边界约束保护用户与项目**。

<table>
<tr>
<td align="center" width="20%"><img src="assets/screenshots/01-today.png" width="210" alt="今天首页"><br><sub>今天 · 访客样例</sub></td>
<td align="center" width="20%"><img src="assets/screenshots/02-on-device-recognition.png" width="210" alt="端侧识别结果"><br><sub>识别与份量确认 · 访客样例</sub></td>
<td align="center" width="20%"><img src="assets/screenshots/03-nutrition-history.png" width="210" alt="营养历史"><br><sub>营养历史 · 合成测试记录</sub></td>
<td align="center" width="20%"><img src="assets/screenshots/04-guided-cooking.png" width="210" alt="烹饪步骤"><br><sub>菜谱与烹饪入口</sub></td>
<td align="center" width="20%"><img src="assets/screenshots/05-cooking-timer.png" width="210" alt="专注烹饪计时"><br><sub>专注烹饪 · 计时</sub></td>
</tr>
</table>

*截图来自 2026‑12‑20/21 的 **HarmonyOS API 24 x86_64 模拟器**验收；访客/内置样例或本机临时库合成数据，非真实个人健康数据。`03` 中合成账号标签已遮除。它们不是真实手机截图，也不证明准确率或生产就绪。详见 [截图来源](assets/screenshots/README.md)。*

## 系统架构

![SmartKitchen 系统架构图：客户端、FastAPI 控制面、模型服务与实验路径](assets/diagrams/system-architecture.svg)

- **客户端**：HarmonyOS NEXT / ArkTS / ArkUI，20 个页面、5-Tab 信息架构；本地状态按“服务器 + 账号”隔离，处理迟到响应、离线提示和演示隔离；端侧 ncnn FP32 推理，权重校验后加载。
- **后端**：Python 3.11 / FastAPI；JWT 保护业务接口；SQLite 本地状态；20+ API 模块覆盖识别、整餐、营养、历史、报告、菜谱、健康记录、模型分发等；默认仅绑定 `127.0.0.1`，CORS 默认关闭，全局异常返回通用 500 文案并对日志脱敏。
- **模型服务**：服务端 25 类家常菜采用 4 成员异构集成；端侧为蒸馏的 MobileNetV3‑Large 学生（ncnn FP32）；整餐分割/克重标定属于研究验证，不包装成生产保证。
- **实验路径**：INT8、TinyCNN/QAT、端云级联与 RK2206/MQTT 均有代码或研究记录，但**没有进入正式部署/硬件验证**；图中以虚线明确区分。完整解释见 [docs/architecture.md](docs/architecture.md) 与 [docs/ai-engineering.md](docs/ai-engineering.md)。

## 当前真实状态

| 范围 | 状态 | 已验证的事实 | 未验证 / 不宣称 |
|---|---|---|---|
| HarmonyOS 客户端 | **功能实现，模拟器验收** | 20 个路由、5-Tab、识别/营养/菜谱/烹饪/报告/设置等流程；**206/206** ArkTS 单元测试（2026‑12‑21）；模拟器 UI 与截图证据 | 真实手机相机、TTS、低内存、真实图库与桌面组件未认证；未发布到应用商店 |
| 服务端识别 | **实现，内部验证** | 25 类菜品 4 成员集成 **93.76% Top‑1（2,511 / 2,678）**，内部验证集、真实 serving 路径（2026‑11‑05/06） | 不是通用真实场景准确率；4 成员依赖本机缓存，隔离评测只加载到 3/4 成员；无外部总体基准 |
| 知识蒸馏 / 端侧学生 | **实现，PC 验证 + 模拟器集成** | v10 MobileNetV3‑Large 在相同 2,678 张内部验证集上 **92.27% Top‑1 / 98.66% Top‑3**（center 预处理，PC 口径）；ncnn 打包进模拟器 | 设备端准确率未对拍；24/25 演示集不是准确率；训练/蒸馏代码与权重不公开 |
| 端侧 ncnn | **FP32 实现，模拟器验收** | 25 张演示图 **24/25**；UI 平均 **80 ms**（含首图、不含首次模型装载）；异步 100/100 顺序、10/10 并发 | x86_64 模拟器，不是真实手机；没有真机延迟/准确率/温控/低内存结论 |
| INT8 / PTQ / QAT | **实验，部分已否决** | dish25 ncnn INT8 约 4.35 MB PC 产物；模拟器试用仅 **1/25** → 回退 FP32、移除资产；TinyCNN PTQ 74.44%（4 类粗分、fake‑quant 仿真）；QAT 73.52% 弃用 | **INT8 未部署**；板端从未实跑；旧 QAT 75.83% 属于旧数据，不引用 |
| 整餐分割 / 克重 | **研究验证，小样本** | 49 张整餐图：分割 F1 **0.503** vs 3×3 网格 0.364（逐图配对 p=0.0077）；面积占比与标注面积 r=0.818（纯分割口径） | 样本小、类别覆盖有限；权重缺失回退网格；ECUSTFD 12.0% 只是 18 类类内平均；**服务端克重仍是面积占比×假设总重**，未接标定 |
| 模型 OTA | **实验性，默认关闭** | RSA‑2048 清单签名、SHA‑256、代际 active/previous、回滚/黑名单、路径防护；模拟器 T1、T3–T7 证据（T2 公网托管、T5 取消按钮未单独认证） | 公网 HTTPS 全链路未完成；真机安装未认证；默认 flag 关闭；不是已上线 OTA |
| 开发板 / MQTT | **原型，硬件未验证** | C 固件与 MQTT/WebSocket 桥接代码存在；TinyCNN 权重及导出文件 | 板卡未到货、未烧录、未串口/实机测试、未 MQTT 联调；不声称“三端协同完成” |
| AI 营养师 | **实现，联网路径待复验** | 后端可选接入外部 LLM；离线知识库/引导回退可用并出现在 UI 验收 | 最新验收未调用付费回复；在线超时/上下文/质量未在 12 月复测；不是医疗建议 |
| 人脸登录 | **代码存在，未在本作品集展示** | 服务于成员管理；历史安全审计曾发现活体/帧处理问题 | 未做最新端到端/真机认证；不宣称“已完成人脸登录”；不从本仓库提供任何生物特征实现 |
| 自动化测试 | **本地通过，CI 未启用** | 后端完整测试树 **192 passed, 1 skipped**（缺 UEC‑256 数据）；UI **206/206**；路由/模型哈希/发布钩子等静态门禁 | 私有库 Actions 已禁用；不做远程 CI 已通过声明；无生产 SLA；测试不能替代真机/在线验收 |

完整状态矩阵与“为什么旧数字不能用”见 [docs/project-status.md](docs/project-status.md) 与 [benchmarks/model-evaluation.md](benchmarks/model-evaluation.md)。

## AI 工程：做了什么，也做错了什么

### 多模型集成推理

服务端 25 类菜品用 4 个异构成员做集成（含 CLIP 系分类头、DINOv2 探针与微调头），以内部 2,678 张验证集评估 **93.76% Top‑1**。它提升了内部集表现，但项目没有把这个数字包装成“通用准确率”：4 成员需要本地缓存、隔离环境曾退化为 3/4 成员、没有外部总体基准。端侧只部署蒸馏后的学生模型，而不是把服务端集成都塞进手机。

### 知识蒸馏与轻量化

v10 学生（MobileNetV3‑Large）把服务端多成员教师的能力压缩到可在端侧 ncnn 运行的模型：相同 2,678 张验证集、与 App 一致的 center 预处理下 **92.27% Top‑1 / 98.66% Top‑3**（PC 口径）。App 中的 24/25 是链路演示，**不是**设备端准确率。蒸馏/训练配方、教师 logits、权重与数据不随本仓库公开。

### 端侧推理：FP32 跑通，INT8 被实验否决

- 当前 App 打包的是 **FP32 ncnn/JS 回退** 资产；未启用 INT8。
- 真正量化后的 dish25 INT8 约 **4.35 MB**，在模拟器临时包中只答对 **1/25**，出现坍缩，随即回退 FP32 并移除资产、复测 24/25。**这一负结果保留在作品集里**，因为没有它，“INT8 一致率 100%”之类的仿真口径很容易被误写成部署成果。
- 另有面向开发板的 TinyCNN 粗分类研究：4 类粗分、PTQ fake‑quant 74.44%；板子没到货，固件从未运行；QAT 扩数据后掉到 73.52%，已弃用。详见 [docs/ai-engineering.md](docs/ai-engineering.md)。

### 整餐分析：研究信号，不是生产承诺

49 张整餐图上，实例分割相对 3×3 网格把 set-level F1 从 0.364 提到 0.503（逐图配对 p=0.0077），误报从 95 降到 37；但样本量小、标签覆盖窄、召回提升有限；权重缺失会回退网格。整餐页面可以作为产品能力展示，**准确率与克重数值不进入对外承诺**。克重标定研究也同理：12.0% 只是 18 类的类内平均，跨类误差 88–90%，且未接入服务端。

### 模型版本管理与 OTA：先保证可回滚，再谈上线

当前实现覆盖签名清单、逐文件 SHA/大小校验、类别数绑定、代际目录、坏代际回滚与黑名单、路径安全分发；模拟器验证了 T1、T3–T7 的签名/下载/安装/回滚/设置入口场景（T2 公网托管与 T5 取消按钮路径未单独认证）。但公网 HTTPS E2E 未完成、真机未认证、feature flag 默认关闭。因此作品集把 OTA 标为**实验性**，不称“已上线”。

## 性能与质量：可复核的数字

完整方法、硬件、P50/P95、冷/热口径与失败归因见 [benchmarks/inference-performance.md](benchmarks/inference-performance.md)、[benchmarks/model-evaluation.md](benchmarks/model-evaluation.md) 和 [benchmarks/test-methodology.md](benchmarks/test-methodology.md)。

| 证据 | 结果 | 口径（必须与数字同框） |
|---|---:|---|
| ArkTS 单元测试 | **206 / 206** | 2026‑12‑21 本地 Hvigor；模拟器项目；不是真机 E2E |
| 后端测试（完整后端测试树） | **192 passed + 1 skipped** | 2026‑12‑20，约 123 s；skip 为缺 UEC‑256 数据集；全部测试树不随此作品集发布 |
| 模拟器端侧演示集 | **24 / 25**；UI 平均 **80 ms** | API 24 x86_64 模拟器；25 张内置演示图；FP32；首次模型装载不计；**不是准确率，不是真机** |
| 25 类家常菜 · 服务端 4 成员 | **93.76% Top‑1**（2,511 / 2,678） | 内部验证集；2026‑11‑05/06；v7 依赖本机缓存；非通用准确率；历史 2,676 子集 93.80% 已退役 |
| 25 类家常菜 · 端侧学生 v10 | **92.27% Top‑1 / 98.66% Top‑3** | 同一 2,678 张内部验证集；PC、center 预处理；设备端未对拍 |
| 15 类食材 · 472 图 CPU 实验 | **465 / 472** Top‑1；4 线程均值 **160.41 ms**、P95 **218.74 ms** | 内部图库类图片、单轮、含读图/解码、不含 HTTP；无法排除训练重叠；**不作外推** |
| 真实 HTTP 后端（单并发） | 5 场景服务端均值 **4.0–597.5 ms**；冷启动 16.17–16.42 s | 04R-A 隔离环境；CPU float32 垫片；家常菜仅 3/4 成员；每场景 1 图 × 30 次；非原生性能/并发 |
| 同一 CLIP 编码器 | CPU 69.33 ms vs CUDA 5.65 ms（热态均值） | RTX 4060 Laptop；15 图；纯编码器前向、预处理不计；未改生产调度 |
| INT8 dish 尝试 | **1 / 25** → 否决 | 模拟器临时包；已回退 FP32；未部署 |

> 这些数字大多是**单轮、小样本、内部集、模拟器或自有硬件**。项目用它们证明“某一具体口径下发生了什么”，而不是证明泛化能力或生产 SLA。若需要一句话给面试官：**“我能把指标测清楚，也能清楚地说出它不能说明什么。”**

## 技术难点与取舍

1. **离线体验与可信记录的边界**：端侧识别不依赖后端，但“识别出来”不等于“记录成功”。客户端先让用户确认名称/份量，记录需要配置服务器时才走在线；离线时用明确的状态与设置入口说明，而不是假装成功。
2. **账号/服务器切换后的状态污染**：异步识别与本地写入可能乱序。客户端用“服务器 + 账号”作用域、请求序号/代次、迟到响应丢弃、按账号隔离的存储键和回执 ID 绑定撤销，降低旧身份数据覆盖新界面的风险。
3. **模型体积、内存与延迟的三角**：服务端用异构集成换内部精度；端侧用蒸馏学生换可部署性；INT8 因实测失败被否决；GPU 编码器虽快，但当前生产推理仍以 CPU/FP32 基线为主——没有把“局部组件快”写成“系统全面加速”。
4. **先证据、后结论**：项目维护了数字口径表与“禁用旧数字”规则，把 92.50/94.26/90.56 等清洗前口径、93.80 退役子集、75.83 旧 QAT、12.0% 克重 MAPE 等从对外结论中拆开；保留错误样本与失败实验，而不是只留下最好看的一行。
5. **API/安全默认值**：本地服务默认回环、JWT 保护业务接口、全局错误只回通用文案、日志脱敏、上传体积/像素/格式与解压炸弹校验、模型分发严格路径约束、OTA 校验失败回滚。它们不是生产合规认证，但体现了对失败路径的工程意识。

## 我的职责

独立开发与维护（个人毕业设计/项目）：产品与交互定义、服务端与客户端实现整合、模型评估与集成、端侧部署链路、性能/测试/发布证据、文档与风险边界。开发过程使用 AI 编码与审查工具辅助；**是否采纳、如何整合以及最终验证由本人负责**。我不把 AI 工具能力或第三方组件写成个人团队经历，也不把未验证模块说成已完成。

## 仓库导览

- [docs/technical-overview.md](docs/technical-overview.md) — 技术栈、模块地图与关键设计
- [docs/architecture.md](docs/architecture.md) — 系统组件、信任边界与数据流
- [docs/ai-engineering.md](docs/ai-engineering.md) — 集成、蒸馏、端侧、分割、量化与 OTA 的真实状态
- [docs/edge-cloud-design.md](docs/edge-cloud-design.md) — 端云路径、离线/在线边界与未上线研究
- [docs/engineering-workflow.md](docs/engineering-workflow.md) — AI 辅助研发、验证纪律与审查案例
- [docs/project-status.md](docs/project-status.md) — 完成度、实验/退役/未验证矩阵
- [benchmarks/inference-performance.md](benchmarks/inference-performance.md) · [model-evaluation.md](benchmarks/model-evaluation.md) · [test-methodology.md](benchmarks/test-methodology.md)
- [assets/diagrams/ai-model-decisions.svg](assets/diagrams/ai-model-decisions.svg) — 模型决策与“什么没部署”一图
- [code-samples/README.md](code-samples/README.md) — 3 个白名单示教样例及运行方式
- [COPYRIGHT.md](COPYRIGHT.md) · [SECURITY.md](SECURITY.md) · [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)

## 明确不宣称 / Non-claims

- 不宣称通用真实场景准确率、行业领先或“100% 准确”；所有精度都限定为内部验证集/研究集。
- 不把模拟器结果说成真实手机或开发板结果；不把 TinyCNN PTQ 仿真说成固件实跑。
- 不把 INT8、QAT、端云级联、开发板、MQTT、公网 OTA 或人脸登录描述为已部署/已验收。
- 不宣称生产就绪、医疗建议、合规认证或线上稳定性；本仓库不含完整系统，也不构成复刻授权。
- 不宣称旧 README 中的 92.50 / 94.26 / 90.56 / 92.69 / 90.83 / 75.83 等仍是现役数字；它们已被清理或已被更新口径取代。

## 许可与使用

本作品集仓库为**保留全部权利**的作品集材料，不授予 MIT/Apache/GPL 等开源许可；完整版权声明见 [COPYRIGHT.md](COPYRIGHT.md)。据审计时的原项目许可文件，客户端代码为 MIT，后端/训练等为 CC BY-NC 4.0（以原始权利文件为准）；第三方组件与数据集见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。本仓库不批量复制原始代码、权重、数据或论文。安全报告方式见 [SECURITY.md](SECURITY.md)。
