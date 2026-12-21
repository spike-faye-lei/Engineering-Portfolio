"""Permission-tier decision sketch — simplified, sanitized teaching example.

This is *not* the project's policy implementation and not a security boundary.
The real console also performs command allow/deny checks, protected-path
checks, per-worktree jails, result sanitization and auditing. Those details
are deliberately omitted.

What this tiny table illustrates:

* read actions are safe across all tiers;
* higher tiers progressively reduce interruption;
* a hard block can never be overridden by a trusted mode or an approval;
* an approval request is distinct from a denial and from a preview.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class PermissionTier(str, Enum):
    READ_ONLY = "read_only"
    PLAN = "plan"
    ASK = "ask"
    TRUSTED_AUTO = "trusted_auto"


class ActionKind(str, Enum):
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    EXTERNAL = "external"


class Decision(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    PREVIEW = "preview"
    ASK = "ask"


@dataclass(frozen=True, slots=True)
class Request:
    kind: ActionKind
    hard_block: bool = False
    approved: bool = False


def decide(tier: PermissionTier, request: Request) -> Decision:
    """Return a coarse decision for one requested action.

    The ordering is intentional: a hard block is evaluated before any tier
    or approval, so "trusted auto" or an earlier approval cannot bypass it.
    """
    if not isinstance(tier, PermissionTier):
        raise ValueError("unknown permission tier")
    if not isinstance(request, Request):
        raise ValueError("request must be a Request")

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
    # TRUSTED_AUTO still runs hard guards before reaching this branch.
    return Decision.ALLOW
