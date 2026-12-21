# Security Policy / 安全声明

## 中文

### 这是展示仓库，不是可运行的控制台

本仓库是翰林控制台 / Hanlin Console 的脱敏工程案例，**不包含**可执行的控制台、Agent 编排核心、工具执行入口、模型路由策略、内部提示词、访问令牌、API 中转配置、浏览器登录状态、任务数据库或真实会话。展示中的界面来自隔离副本与合成演示数据；模型注册为本地桩服务，未执行真实模型推理。

### 报告安全问题

如果你认为本仓库或原项目存在信息泄露、权限绕过、第三方版权或其他安全问题：

1. 请**不要**在公开 Issue、Discussion 或第三方平台粘贴凭证、个人数据或可被直接利用的细节。
2. 优先使用 GitHub 的私密安全报告渠道（若已启用）；如不可用，请通过 GitHub 账号 `spike-faye-lei` 建立一个不含敏感细节的联系请求。
3. 请说明：受影响位置（可公开定位即可）、问题类型、影响范围与建议修复方式。**不要发送真实令牌或任务内容。**

本仓库不承诺漏洞奖励、响应时效或生产 SLA。原项目的问题应在隔离环境核实，涉及凭证的先撤销/轮换；未经本人授权，不对原仓库执行历史重写、可见性修改或删除。

### 为什么这里不应出现可访问本机的接口

- 本仓库只保留文档、原创示意图、已审核截图与独立改写的示教代码，不包含后端监听入口、MCP 配置、工具白名单/黑名单、真实工作目录或任何运行中的服务。
- 截图使用独立数据目录与合成会话；模型服务使用本地桩，不连接真实模型或外部 API。
- 新仓库初始为 Private；公开前需要完成安全审计与本人最终授权。
- 不在展示中发布内部主机名、IP、端口转发、账号信息或任何本机控制能力。

### 安全设计说明的边界

文档中对权限四档、审批卡、审计与并发限制的描述用于说明工程设计思路，不是可部署实现，也不应被理解为对任意智能体系统的安全保证。更多边界见 [docs/project-status.md](docs/project-status.md)。

## English

### A showcase, not a runnable console

This is a sanitized engineering case study for Hanlin Console / 翰林控制台. It does **not** include a runnable console, Agent orchestration core, tool-execution endpoint, model-routing policy, internal prompts, access tokens, API relay configuration, browser sessions, task database, or real conversations. The UI shown comes from an isolated copy with synthetic demo data; the model registry was a local stub and no real model inference was run.

### Reporting a security issue

If you believe this repository or the original project has an information leak, permission bypass, third-party copyright issue, or other security problem:

1. **Do not** paste credentials, personal data, or directly exploitable details into public issues, discussions, or third-party platforms.
2. Prefer GitHub's private security reporting channel where available; otherwise start a minimal contact request via GitHub account `spike-faye-lei` without sensitive details.
3. Describe the affected location (a public locator is enough), issue type, impact, and suggested fix. **Do not send real tokens or task content.**

No bug-bounty, response-time guarantee, or production SLA is offered. Issues in the original project should be verified in isolation; credentials should be revoked/rotated first. No history rewrite, visibility change, or deletion of the original repository will be performed without the owner's authorization.

### Why no machine-access interface should appear here

- This repository contains only documentation, original diagrams, reviewed screenshots, and independently rewritten instructional code. It includes no backend listener, MCP configuration, tool allow/deny rules, real working directories, or running services.
- Screenshots use an isolated data directory and synthetic sessions; the model service was a local stub with no real model or external API calls.
- New repositories start private and require completed audits plus explicit owner approval before public release.
- No internal hostnames, IPs, port forwards, account details, or local-control capabilities are published.

### Scope of security descriptions

Descriptions of permission tiers, approval cards, audit trails, and concurrency limits explain engineering intent. They are not a deployable implementation and must not be read as a security guarantee for arbitrary agent systems. See [docs/project-status.md](docs/project-status.md) for boundaries.
