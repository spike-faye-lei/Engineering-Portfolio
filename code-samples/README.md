# Selected code samples / 精选代码

Five small, **independently rewritten teaching examples** that show how I think about boundaries, state, permissions and wire formats. They are not production source, cannot reconstruct either system, and intentionally omit the real orchestration cores, routing, prompts, policy lists, weights or data.

五个**独立改写的教学样例**，用于展示我在边界、状态、权限与协议格式上的取舍。它们不是生产源码，无法复刻完整系统。

| Sample | Problem it demonstrates | Relationship to the private project | Explicitly omitted |
|---|---|---|---|
| [`smartkitchen/backend/model_delivery.py`](smartkitchen/backend/model_delivery.py) + [test](smartkitchen/backend/test_model_delivery.py) | Strict artifact-name allowlist; resolve symlinks before containment; return manifest bytes verbatim so signature/SHA scope is preserved; size caps | Derived from the real path-containment/raw-manifest design of the model-delivery endpoint | Router wiring, deployment paths, signing keys, model metadata, full endpoint |
| [`smartkitchen/inference/recognizer_contract.py`](smartkitchen/inference/recognizer_contract.py) + [test](smartkitchen/inference/test_recognizer_contract.py) | Typed recognizer contract, bounded confidence, explicit degraded/fallback state | Abstracted from “recognisers can be unavailable; fall back with explicit state” | Weights, ensemble graph, preprocessing, thresholds, training/compression code |
| [`smartkitchen/client/request_guard.mjs`](smartkitchen/client/request_guard.mjs) + [test](smartkitchen/client/request_guard.test.mjs) | Scope/epoch invalidation + latest-request guard so stale async responses cannot overwrite current UI state | JavaScript reference adaptation of account/server scope and stale-response guards in the ArkTS client | ArkTS implementation, storage schema, API calls, auth tokens, UI code |
| [`hanlin/approval_policy.py`](hanlin/approval_policy.py) + [test](hanlin/test_approval_policy.py) | Four permission tiers as an explicit table; hard blocks before trusted/approved; approval distinct from preview/deny | Sanitised sketch of one design axis | Real command allow/deny lists, protected paths, escape checks, worktree jail, result sanitisation, audit, timeouts |
| [`hanlin/openai_sse.py`](hanlin/openai_sse.py) + [test](hanlin/test_openai_sse.py) | OpenAI-style SSE: text deltas, tool-call argument JSON string, terminal finish frame and separate `[DONE]`; Unicode-safe | Wire-format sketch | Gateway routing, authentication, cancellation, concurrency gates, model adapters, HTTP handlers |

## Run

From the **repository root**, Python 3.11+ and Node.js 18+:

```bash
python -B -m pytest \
  code-samples/smartkitchen/backend/test_model_delivery.py \
  code-samples/smartkitchen/inference/test_recognizer_contract.py \
  code-samples/hanlin/test_approval_policy.py \
  code-samples/hanlin/test_openai_sse.py -q

node --test code-samples/smartkitchen/client/request_guard.test.mjs
```

Expected on the audited environment: Python **58 passed, 1 skipped** (26 SmartKitchen + 32 Hanlin; skip: Windows symlink creation is not permitted for the containment test), Node **6 passed**. No network, model, API key or project dependency is required: the Python samples use the standard library + pytest; the JS sample uses Node's built-in test runner.

## Why these five

- **Model delivery** shows that “path safe” means resolving links, not just checking prefix strings, and that raw bytes can be a security property.
- **Recognizer contract** shows explicit degraded states instead of a silent default label or zero confidence.
- **Request guard** shows client-side stale-response protection; it is **not** a substitute for server-side authorisation or token revocation.
- **Approval policy** shows that ordering is part of a safety design: a hard block must precede trust tiers and approval.
- **SSE sample** shows exact wire framing; it does not implement the gateway.

## Honest framing

- `approval_policy.py` is a simplified table. The real product can downgrade a trusted command to per-call approval when it falls outside an allowlist; that and other safeguards are omitted.
- `openai_sse.py` is a wire-format sketch, not a working OpenAI server.
- None of the samples is copied from the original production trees; the original Hanlin Console is MIT-licensed, while this portfolio is an independent all-rights-reserved work. See [COPYRIGHT.md](../COPYRIGHT.md) and [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
- The subproject copies of the same files under `projects/SmartKitchen/code-samples/` and `projects/Multi-Agent/code-samples/` are the earlier self-contained versions; the root copies above are the canonical consolidated samples and have the same behaviour and tests.
