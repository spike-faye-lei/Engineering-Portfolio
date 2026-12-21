# Safety, Permissions and Audit / 安全、权限与审计边界

> **Application-level guardrails, not a sandbox.** Hanlin Console was built to make a local coding agent's actions visible and interruptible. It does not turn an untrusted model or untrusted local process into a safe one. This document explains the design and what it does **not** guarantee; it intentionally omits exact allow/deny lists, parser rules, path algorithms and jail code.

## 1. Design goals

1. **User intent is explicit.** A tool action is not automatically trusted because a model proposed it; the user picks a permission tier and can inspect/approve actions.
2. **Deny beats convenience.** Hard block conditions are checked before tier or prior approval; an “auto” mode cannot override a hard block.
3. **Every change is inspectable.** Writes are backed up; diffs and an audit trail are kept; file changes can be reviewed and reverted.
4. **Scope is local.** Service binds loopback by default. LAN use is explicit and token-protected. External cloud model use requires an operator-configured guest.
5. **Limits are stated.** The implementation is application-level; it has no OS sandbox, no tenant model and no formal security certification.

## 2. Four permission tiers

| Tier | Intended behavior in one sentence | Typical use |
|---|---|---|
| **Read-only** | Inspect only; mutating/executing/external actions are denied | Reviewing unfamiliar code or running a safe audit |
| **Plan** | Show what would be done; mutating actions are previewed, not executed | Reviewing a proposed change before applying it |
| **Ask** | A tool action pauses on an approval card; user may allow or deny; timeout/deny/cancel are explicit | Default cautious interactive work |
| **Trusted auto** | Non-blocked actions run without per-call confirmation; hard guards still apply | Sandboxed personal project, short repetitive work |

**Important:** the tiers are **not** a complete safety taxonomy. “Trusted auto” deliberately removes the per-call interruption; it is not a sandbox and should not be used where the model's actions are unacceptable without review. Read-only still consumes model/disk resources and may run read operations with side effects in the outside world (for example, a read tool invoking a configured external process).

A simplified decision-table teaching example is in [`code-samples/orchestration/approval_policy.py`](../code-samples/orchestration/approval_policy.py). It is **not** the real policy; the real project also applies environment-specific path, command, jail and result-sanitization checks.

## 3. Hard guards and execution boundaries

The project implements several layers *around* the permission tier. The exact rules are not published, but their roles are:

- **Tool classification and approval gate.** A requested action is classified as a read, write, execute or external/tool action. The tier determines whether it is allowed, previewed, asked about or denied. Approval requests have an in-memory lifecycle (pending → allow/deny/timeout/cancel).
- **Command execution controls.** Commands are argv-based and constrained by an operator-configurable allowlist plus deny lists and parser checks; interpreter-escape patterns are rejected. The workspace does **not** rely on string-matching `"rm"` alone, and the details are intentionally not a public bypass guide.
- **Path and workspace boundaries.** Protected system/configuration locations cannot be modified; the selected workspace is the default writable scope. In duel mode, each candidate is confined to its own worktree.
- **Result sanitization.** Tool output returned to the model is sanitized to reduce prompt-injection through tool output. This reduces one class of risk; it does not make arbitrary web/file content trustworthy.
- **Audit and recovery.** Approval decisions, tool calls and outcomes are recorded. Writes have backups; Python syntax failures trigger rollback; change records support diff inspection and revert; a shadow snapshot supports a broader restore.

These guards are **best-effort application-level controls**. They run in the same OS user context as the app. A hostile local process with the same privileges can inspect or alter the data directory, config and process memory. Do not run the console as an administrator/root.

## 4. Network and identity boundary

| Boundary | Current design | What it does not provide |
|---|---|---|
| Local browser ↔ local server | Loopback by default; token-protected APIs; CSRF/Host checks; per-client rate limits; WebSocket origin/token checks | A hardened auth system; no user accounts, RBAC or multi-tenant isolation |
| LAN access | Explicit opt-in; access token must be entered manually by remote devices; token only shown to loopback requests | TLS termination, safe public exposure or protection on hostile networks; LAN is plain HTTP and only for trusted networks |
| Token configuration | Desktop launch enables an authentication default. Direct backend launch with a config that omits `require_token` may not enforce a token | Safe-by-default standalone deployment for arbitrary hosts |
| Model traffic | Local Ollama by default; cloud guest only if explicitly configured | A guarantee about third-party model provider data handling; configured credentials are stored as local config data (not encrypted at rest by default) |
| MCP | Operator-declared stdio servers run as local child processes and become tools under the same approval policy | Sandboxing untrusted MCP packages or remote transport |
| ComfyUI / other local services | Optional experimental dependencies | Isolation or security review of those services |

**The portfolio itself exposes none of these surfaces.** There is no server, config, token, endpoint, MCP manifest, prompt or tool implementation in this repository.

## 5. Approval lifecycle (conceptual)

```text
model proposes tool action
          │
          ▼
 classify action ──► hard guard? ──yes──► DENY (recorded)
          │ no
          ▼
 consult permission tier
   ├─ read-only ──► deny
   ├─ plan ───────► preview only
   ├─ ask ────────► pending approval → allow / deny / timeout / cancel
   └─ auto ───────► allow (hard guards already passed)
          │
          ▼
 execute → sanitize/record result → feed back to model or stop
```

Approvals are in-memory, tied to the running process. A restart clears pending approvals and reconciles interrupted runs rather than silently continuing them. This is safer than auto-resuming an approval, but it means approvals cannot be delegated to a durable workflow engine.

## 6. Security hygiene boundary of the original source

The original worktree and history contained source-hygiene items that make it unsuitable for direct publication. They are **not copied into this portfolio**. The owner should complete credential rotation, privacy/path cleanup and history review in an isolated copy before exposing any original repository. This portfolio is built from an **allowlist**, not from a copy of that history.

## 7. What is not guaranteed

- No claim of “secure”, “production-grade”, “sandboxed”, “audited” or “unbypassable”.
- No guarantee against prompt injection, model error, malicious MCP servers, malicious local processes or OS-level compromise.
- No guarantee that an auto-approved action is reversible; backups do not cover every possible external side effect.
- No formal threat model, penetration test, compliance certification or privacy impact assessment has been published.
- Security findings and tests are point-in-time; they are not a warranty.

See [SECURITY.md](../SECURITY.md) for the private reporting route and [project-status.md](project-status.md) for the audited status of specific controls.
