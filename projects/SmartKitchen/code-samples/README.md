# Selected Code Samples / 精选代码样例

These are **small, independently rewritten teaching examples**, not production source code. They show the kind of engineering decisions made in the private project without providing a path to reproduce the full system.

本目录是**独立改写的少量教学示例**，不是生产源码。它们用于说明私有项目中的工程取舍，不构成复刻完整系统的路径。

## Whitelist and transformation / 白名单与改写说明

| Sample | Pattern demonstrated | Relationship to the private project | Explicitly omitted |
|---|---|---|---|
| [`backend/model_delivery.py`](backend/model_delivery.py) + [test](backend/test_model_delivery.py) | Safe artifact lookup: strict name allowlist, resolved-path containment, raw manifest bytes, size cap | Derived from the real path-containment / raw-manifest design added for the model-delivery endpoint | Router wiring, deployment paths, signing keys, model metadata, full endpoint |
| [`inference/recognizer_contract.py`](inference/recognizer_contract.py) + [test](inference/test_recognizer_contract.py) | Typed recognizer contract, bounded confidence, explicit degraded/fallback state | Abstracted from the real "recognizers can be unavailable; fall back with an explicit state" design | Any model weights, ensemble graph, preprocessing, thresholds, training or compression code |
| [`client/request_guard.mjs`](client/request_guard.mjs) + [test](client/request_guard.test.mjs) | Scope/epoch invalidation and latest-request guarding for async UI state | JavaScript reference adaptation of the account/server scoping and stale-response protections in the ArkTS client | ArkTS implementation, storage schema, API calls, auth tokens, UI code |

Everything else has been left out by design: the complete API surface, database schema and migrations, authentication implementation, model registry, inference pipeline, training/evaluation scripts, compression/QAT code, prompts, fixtures, and deployment configuration.

## What is intentionally *not* shown / 明确不展示

- Model weights, model architecture definitions, training data, label maps, teacher logits, calibration thresholds, or model compression code.
- Full business logic for recognition, nutrition calculations, health scoring, recommendations or AI-dietitian prompting.
- Internal prompt assets, private endpoints, credentials, user data, or anything that would expose a running system.
- Complete, directly deployable implementations. The snippets are deliberately local and small; they cannot be dropped into a product to recreate SmartKitchen.

## Run the examples / 运行示例

From the repository root, on Python 3.11+ and Node.js 18+:

```bash
python -m pytest code-samples/backend/test_model_delivery.py code-samples/inference/test_recognizer_contract.py -q
node --test code-samples/client/request_guard.test.mjs
python -m pytest tests/ -q
```

The Python examples use only the standard library and `pytest`; the JavaScript example uses only Node's built-in test runner. No network access, model download, API key, or installed project dependency is required.

## Review notes / 复核要点

- `model_delivery.py` resolves symlinks **before** checking containment and rejects names outside a simple allowlist; the test keeps an out-of-root file and proves it cannot be read. It returns the manifest bytes verbatim because re-serialising would change the client's signature/SHA scope — a real integration pitfall.
- `recognizer_contract.py` validates confidence at the boundary and makes fallback/degraded state explicit instead of returning a silent default. It is an interface sketch, not the project's real ensemble.
- `request_guard.mjs` is a deliberately scope-agnostic primitive; the caller supplies a string identifying server + account. It prevents a late response from an old identity or old request from overwriting current UI state. It is **not** a substitute for server-side authorization or token revocation.
