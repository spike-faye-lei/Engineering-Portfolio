# Selected Code Samples / 精选代码样例

Small, independently written teaching examples. They illustrate design choices without exposing Hanlin Console's orchestration core, routing strategy, prompts, tool policy rules, credentials, or runnable service.

本目录为**独立编写的少量教学示例**，用于说明设计取舍；不包含翰林控制台的核心编排、路由策略、提示词、工具规则、凭证或可运行服务。

## Whitelist and transformation / 白名单与改写说明

| Sample | Pattern illustrated | What is intentionally left out |
|---|---|---|
| [`orchestration/approval_policy.py`](orchestration/approval_policy.py) + [test](orchestration/test_approval_policy.py) | Four permission tiers as an explicit decision table; hard blocks take precedence over trusted modes and approvals; approval is distinct from preview/deny | The real command allow/deny lists, protected paths, interpreter-escape checks, worktree jail, result sanitization, timeout and audit logic; exact policy is **not** reproduced |
| [`orchestration/openai_sse.py`](orchestration/openai_sse.py) + [test](orchestration/test_openai_sse.py) | OpenAI-style SSE wire format: text deltas, tool-call argument JSON string, terminal finish chunk and `[DONE]` sentinel; unicode safe | Gateway routing, authentication, cancellation, concurrency gates, model adapters, error mapping and HTTP handlers |

Not included by design: `backend/main.py`, orchestration thresholds, fixed-role prompt text, model routing tables or prompts, the tool line protocol, MCP adapter core, full sandbox/approval implementation, config/session databases, UI code, screenshots of real sessions, or any information that would let a reader reconstruct a live control surface.

## Honest framing / 诚实口径

- The permission sample is a **simplified table**, not the project's policy. For example, the real project can downgrade an otherwise trusted command to a per-call approval when it falls outside an allowlist; that and other safeguards are omitted here.
- The SSE sample is a **wire-format sketch**, not a working OpenAI server. The real gateway handles model routing, tool-call replay, explicit cancellation and authentication; none of that is shown.
- These are not copied from the original repository. The original project is MIT-licensed; this portfolio is an independent all-rights-reserved work. See [COPYRIGHT.md](../COPYRIGHT.md) and [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).

## Run the examples / 运行示例

From the repository root, Python 3.11+ and pytest:

```bash
python -m pytest code-samples/orchestration/test_approval_policy.py code-samples/orchestration/test_openai_sse.py -q
python -m pytest tests/ -q
```

No network, model, API key, or project dependency is required. A normal run should show **32 passed** for the two sample test modules (26 permission-table cases + 6 SSE cases).

## Review prompts / 复核要点

1. Does `decide()` short-circuit a hard block before consulting the tier or approval? It should.
2. Does `READ_ONLY` deny non-reads while `PLAN` returns a preview instead of executing? It should.
3. Does `tool_call_delta` keep `arguments` as a JSON string, and reject malformed JSON? It should.
4. Does `done_frame()` stay a separate `[DONE]` sentinel rather than a JSON chunk? It should.
