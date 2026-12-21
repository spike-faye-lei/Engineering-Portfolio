# Security Policy / 安全声明

## 中文

### 这是展示仓库，不是生产系统

本仓库是 SmartKitchen 的脱敏工程案例，不包含可部署的完整系统、模型权重、训练数据、真实用户记录、生产配置或访问凭证。文档中出现的接口、组件与流程用于说明设计，不构成生产部署承诺。

### 报告安全问题

如果你认为本仓库或原项目存在信息泄露、版权或安全问题：

1. 请**不要**在公开 Issue、Discussion 或第三方平台粘贴密钥、个人数据或可利用细节。
2. 优先使用 GitHub 的私密安全报告渠道（若仓库/账号已启用）；如不可用，请先通过 GitHub 账号 `spike-faye-lei` 建立一个不含敏感细节的联系请求，说明希望使用私密渠道。
3. 报告时请提供：受影响的文件/页面（可公开定位即可）、问题类型、影响范围与建议修复方式。**不要发送真实凭证值或原始个人数据**。

本仓库不承诺漏洞奖励、响应时效或生产 SLA。涉及原始私有系统的问题应先在本地隔离环境核实，再决定是否轮换凭证或修复历史；未经授权不会对原仓库执行历史重写或可见性修改。

### 已采取的基本做法

- 展示仓库使用独立目录与全新 Git 历史，不复用原仓库 `.git`。
- 代码样例为脱敏改写示例；不包含模型权重、训练流水线、内部提示词或完整业务实现。
- 截图来自脱敏后的模拟器验收或明确标注的合成演示；已检查画面与文件元数据。
- 新仓库初始为 Private；公开前需完成审计与本人最终授权。
- 依赖与第三方组件说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

### 不在本仓库范围内

生产部署、真实用户数据处理、真实设备安全认证、第三方服务接口、模型供应链安全、完整后端的渗透测试结论。**请勿将本作品集视为任何生产安全或合规认证。**

## English

### Showcase repository, not a production system

This is a sanitized SmartKitchen engineering case study. It does not contain the deployable full system, model weights, training data, real user records, production configuration, or access credentials. Interfaces and flows described here explain design decisions; they are not a production deployment commitment.

### Reporting a security issue

If you believe this repository or the original project has an information leak, copyright issue, or security problem:

1. **Do not** paste credentials, personal data, or exploit details into public issues, discussions, or third-party platforms.
2. Prefer GitHub's private security reporting channel if enabled. If not available, open a minimal contact request via GitHub account `spike-faye-lei` without sensitive details and ask for a private channel.
3. Include the affected file/page (a public locator is fine), issue type, impact, and suggested fix. **Do not send real credential values or raw personal data.**

This repository offers no bug-bounty, response-time guarantee, or production SLA. Issues in the original private system should be verified in an isolated local environment before rotating credentials or rewriting history. No destructive history rewrite or visibility change will be made without authorization.

### Baseline practices

- The showcase lives in an independent directory with a fresh Git history and does not reuse the original repository's `.git`.
- Code samples are sanitized, rewritten examples; no weights, training pipelines, internal prompts, or complete business logic are included.
- Screenshots come from sanitized emulator evidence or clearly labelled synthetic demos; both visual content and file metadata were reviewed.
- New repositories start private and require completed audits plus explicit owner approval before any public release.
- See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for third-party components.

### Out of scope

Production deployment, real-user data processing, real-device security certification, third-party service endpoints, model supply-chain security, and penetration-testing claims for the full backend. **Do not treat this portfolio as a production security or compliance certification.**
