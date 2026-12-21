# Hanlin Console · 翰林控制台

**本地优先的多模型编码指挥台** — 将一组本地 LLM 组织成可审计的工程流水线：路由 → 起草 → 验收 → 修复，并在工具执行、文件修改和对外协议之间设置人工审批与安全边界。

[简体中文](README.md) · [English](README_EN.md) · [架构](docs/architecture.md) · [运行模式](docs/orchestration.md) · [安全边界](docs/safety-and-permissions.md) · [状态](docs/project-status.md) · [安全声明](SECURITY.md)

> **作品集版说明**：本仓库是面向求职展示的脱敏工程案例，**不是可运行产品**。原项目的编排内核、内部提示词、模型路由策略、工具协议/安全规则、配置、会话与任务记录、API 密钥和 IM 桥均不在本仓库。界面图来自隔离副本与**合成演示数据**（图上已加注），模型注册使用本地桩，**没有执行真实模型推理**。
>
> 项目曾用名 Team Console / 天团控制台；本作品集使用 **Hanlin Console / 翰林控制台**。快照：2026-12-21。功能范围以原项目 tag `v0.1.2` 为基线；验证副本还包含该 tag 之后的未提交工作树改动（仅用于测试，不代表已发布功能）。本仓库不公开原源码。

## 先说清楚：它是什么，不是什么

**它是：** 一个单机、本地优先的多模型编码控制台。当前实现把本地模型编组为三种**固定工作模式**：

- **对话**：规则 / 小模型分类 / 历史评分的模型路由 + 有界工具循环 + 审批与审计。
- **合议**：初稿 → 验收评审 → 可用时的对抗复核 → 定向修复，循环到通过或上限。
- **对决**：两个候选模型**串行**在隔离 worktree 中作答/改代码 → 盲评 → 采纳补丁或丢弃。

**它不是：** 通用多 Agent 框架、自主 planner、DAG 任务编排器、Agent 群聊/蜂群、并行多 Agent 开发平台、OS 级安全沙箱或分布式调度系统。**没有**开放规划器、动态角色生成、自动合并冲突或生产级多租户。

这个边界是作品集的一部分：展示的是在真实约束下如何把“自主性”关进可审批、可审计、可回滚的工程流程，而不是把“多 Agent”当作营销词。

## 界面 / Interface

![Hanlin Console 首页（隔离副本 + 合成演示数据）](assets/screenshots/hanlin-console-synthetic-demo.png)

*隔离副本 + 合成会话标题 + 本地桩模型注册；图中 `合成演示数据 · SYNTHETIC DEMO` 为后加水印。**不是真实任务记录，也不是模型推理结果。** 来源与边界见 [assets/screenshots/README.md](assets/screenshots/README.md)。*

## 核心工程能力

| 能力 | 实际完成度 | 证据与边界 |
|---|---|---|
| 本地模型接入与统一流式接口 | 已实现 | Ollama 本地池 + 可选 OpenAI 兼容 guest；统一 `llm_stream` 返回形态；见 [架构](docs/architecture.md) |
| 显存驻留与模型替换 | 已实现（机制） | 面向资源受限本机的串行加载/卸载锁与失败替补；**本次未在真实 GPU 上复测**；不是分布式调度 |
| 工具循环与文件变更账本 | 已实现 | 读/改/写/跑/生图/角色/MCP 工具；6 轮上限；写入前备份、语法校验失败回滚、diff 与可回滚账本 |
| 权限四档 + 人工审批 | 已实现并测试 | 只读 / 计划 / 逐次询问 / 自动；审批卡、超时、拒绝、取消；**应用层**边界，不是 OS 沙箱 |
| 固定角色“合议”流水线 | 已实现并测试 | 语法/测试门 + LLM 验收评审 + 条件对抗复核 + 定向修复；**不是**静态分析或人工审查 |
| 隔离式“对决”与补丁采纳 | 已实现并测试 | 串行候选 + detached worktree + 盲评 + `adopt/discard`；冲突显式失败（409）；**不是并行开发/自动合并** |
| OpenAI 兼容 API | 已实现并测试 | `/v1/models`、`/v1/chat/completions`（SSE、tool calling、显式取消、并发闸）；范围窄，不提供 embeddings/audio/responses |
| MCP 生态接口 | 已实现/部分验证 | 外部 stdio MCP client（20 项测试）；6 工具 MCP server（协议 smoke 通过）；**真实 DSH 宿主端到端未复验** |
| 集成测试（原隔离副本可复跑） | 已实现 | fake Ollama / 假 MCP / fake 时钟；隔离副本 187 项收集，186 通过 + 1 跳过（预期模型目录环境）；测试夹具不随本仓库发布，详见下文 |
| Vitals / 生图 / IM / step cache | 实验或未提交 | 默认关闭 / 依赖外部 ComfyUI / 未提交无测试；**不计入核心承诺** |

## 工程亮点

### 1. 本地模型“编组”，而不是 API 包装

统一流式调用口同时服务对话、合议、对决与对外网关；针对本机有限显存设置可重入锁、驻留预算、加载/卸载顺序和同家族替补。模型路由是**工程规则 + 小模型分类 + 历史结果评分**的组合，**不是**学习型路由器；路由质量没有基准指标，不宣称“最优派单”。

### 2. 把自主性放进审批与可回滚边界

- 四档权限是显式决策表；只读、计划（只预览）、逐次询问（审批卡）与信任自动之间可切换。
- 命令白名单、破坏性命令与解释器逃逸拦截、受保护路径、对决 worktree 围栏、工具结果净化与审计留痕在**任何档位**都先于执行发生。
- 写前备份、`.py` 语法错误自动回滚、多段 SEARCH/REPLACE 失败全或全无；diff 可逐条撤回。
- **诚实边界**：这些都是应用层策略，不是容器或 OS 级隔离；信任自动模式明确代表放弃逐次确认。完整规则不公开，以免成为绕过指南。

### 3. “验收 → 修复”闭环，不是空喊多 Agent

合议模式把角色约束为固定工序：初稿 → 客观检查（语法、由模型生成并真实执行的测试、项目最小测试集）→ 结构化验收评审 → 在存在独立模型家族时的对抗复核 → 定向修复。修复受收敛、重复意见、空稿/缩水与轮数上限约束；未通过时终止并保留当前结果。

**必须说明**：验收/对抗是 **LLM-as-judge**，不是独立静态分析、不是外部安全审计、也不是人工审查；缺少第二模型家族时对抗复核直接跳过。自生成测试可能“自己出题自己过”，不能替代独立验证。

### 4. 对决：串行候选 + worktree 隔离 + 显式采纳

两个候选模型**串行**执行（不是并行），每个候选在独立 detached git worktree 内工作并受围栏约束；产物固化为补丁，由评审模型盲选；用户显式采纳（`git apply --3way`）或丢弃。冲突返回 409，不自动解冲突、不自动合并、不自动回滚。

### 5. 两个生态接口：OpenAI `/v1` 与 MCP

- `/v1` 网关覆盖非流式与 SSE 流式、tool calling、Bearer/本机令牌、显式 `gencancel` 与有界生成并发；15 项测试通过。它不支持完整 OpenAI 协议面。
- 外部 MCP stdio server 可被接为工具，复用同一审批与审计；按 id 路由响应、schema 子集校验、崩溃重拉和负缓存，20 项测试通过。MCP server 暴露 6 个工具，协议 smoke 通过；DSH 宿主内真实端到端仍需复验。

### 6. 无 GPU 也能验证的集成测试

真实 HTTP + 进程内 fake Ollama（NDJSON 流式、分类器、工具调用、显存卸载）与假 MCP 子进程，使路由、委托、网关、工具循环、审批、合议、对决等路径在 CPU 环境可重复测试。**这些测试夹具只存在于原项目的私有审计副本中，本仓库不包含，读者不能直接复跑 187 项。** 测试通过不等于真实模型质量或真实 GPU 性能。

## 验证快照 / Verification snapshot

**隔离副本，2026-12-21。** 从原工作树的 tracked 文件 + 未提交改动复制到独立目录（不含 `.git`、`config.json`、`tasks.db`、`outputs`、`backups`、`eval`、`vitals` 运行数据等），未改原项目。

| 检查 | 结果 |
|---|---|
| Pytest（预期模型目录环境） | **186 passed, 1 skipped**（89.0 s；`OLLAMA_MODELS` 指向测试期望的旧模型目录） |
| Pytest（默认环境，无该覆盖） | 185 passed, **1 failed**（`test_protected_path`；测试硬编码旧模型盘路径，非路径保护整体失效）, 1 skipped |
| OpenAI 网关 / MCP client / 安全专项 | 15 / 20 / 38 项通过 |
| 其他 | 前端 JS 语法 0 失败；MCP server 协议 smoke 通过；FACTS 严格检查发现 3 处文档锚点漂移（未提交改动导致） |
| CI 现状 | 有 pytest / JS 语法 / 覆盖率 / FACTS 的本地 workflow 文件；**未核验远端运行**；覆盖率为非阻断；E2E 不在 CI；FACTS 非 strict。 |
| 未运行 | 真实 GPU/Ollama 生成、真实 DSH 宿主、Playwright E2E、P6 实验重算、生产并发/性能 |

完整口径、失败归因与未测项见 [benchmarks/verification-evidence.md](benchmarks/verification-evidence.md)。**不要引用旧 CHANGELOG 的“全绿”或历史性能数字作为当前结果。**

## 仓库导览

- [docs/architecture.md](docs/architecture.md) — 组件、边界与数据流（脱敏、概念级）
- [docs/orchestration.md](docs/orchestration.md) — 三种模式的真实流程与限制
- [docs/safety-and-permissions.md](docs/safety-and-permissions.md) — 权限/审批/审计设计及不宣称的内容
- [docs/engineering-workflow.md](docs/engineering-workflow.md) — 如何用 AI 编码代理协助开发，同时保留人工决策与验证责任
- [docs/project-status.md](docs/project-status.md) — 完成度、实验、未提交与未验证项
- [benchmarks/verification-evidence.md](benchmarks/verification-evidence.md) — 测试、CI、FACTS 与证据边界
- [code-samples/README.md](code-samples/README.md) — 两个独立改写的示教样例（权限决策表、SSE 协议）
- [assets/diagrams/system-architecture.svg](assets/diagrams/system-architecture.svg) — 系统架构图
- [COPYRIGHT.md](COPYRIGHT.md) · [SECURITY.md](SECURITY.md) · [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)

## 本人职责 / Role

**独立作者与维护者（个人项目）**：产品定义、架构与后端/前端实现、工具与权限边界、测试/证据整理及发布工程。开发过程中使用了 AI 编码代理做实现、重构与交叉审查；**是否采纳、如何整合以及最终验证责任属于本人**。本仓库不把 AI 工具或外部框架的能力写成个人团队经历，也不把原项目的能力描述为已完成的生产系统。

## 许可与边界 / License & boundaries

- 本作品集仓库为**保留全部权利**的作品集材料，不授予开源许可证；见 [COPYRIGHT.md](COPYRIGHT.md)。原始 Hanlin Console 仓库采用 MIT；本仓库不批量复制其源码。
- 本文档所引用的模型、框架、接口与图标的权属见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
- **不宣称**：自主多 Agent、自动任务拆解/DAG、并行开发、独立审计/沙箱、生产级安全、真实 GPU 性能、181/174 项“全绿”、CI 已通过、云端线上效果。
- 本仓库不包含可运行的控制台或任何访问本机/账号/私有仓库的接口；请勿把示意图当作运行说明。安全问题请按 [SECURITY.md](SECURITY.md) 私下报告。
