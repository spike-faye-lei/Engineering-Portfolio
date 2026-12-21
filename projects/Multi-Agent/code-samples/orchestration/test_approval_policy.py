"""Tests for the sanitized permission-tier sketch (stdlib + pytest)."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from approval_policy import ActionKind, Decision, PermissionTier, Request, decide  # noqa: E402


@pytest.mark.parametrize("tier", list(PermissionTier))
def test_reads_are_allowed_everywhere(tier):
    assert decide(tier, Request(ActionKind.READ)) is Decision.ALLOW


@pytest.mark.parametrize("kind", [ActionKind.WRITE, ActionKind.EXECUTE, ActionKind.EXTERNAL])
def test_read_only_denies_every_non_read(kind):
    assert decide(PermissionTier.READ_ONLY, Request(kind)) is Decision.DENY


@pytest.mark.parametrize("kind", [ActionKind.WRITE, ActionKind.EXECUTE, ActionKind.EXTERNAL])
def test_plan_previews_but_does_not_execute(kind):
    assert decide(PermissionTier.PLAN, Request(kind)) is Decision.PREVIEW


@pytest.mark.parametrize("kind", [ActionKind.WRITE, ActionKind.EXECUTE, ActionKind.EXTERNAL])
def test_ask_requests_approval_then_allows(kind):
    assert decide(PermissionTier.ASK, Request(kind)) is Decision.ASK
    assert decide(PermissionTier.ASK, Request(kind, approved=True)) is Decision.ALLOW


@pytest.mark.parametrize("kind", [ActionKind.WRITE, ActionKind.EXECUTE, ActionKind.EXTERNAL])
def test_trusted_auto_allows_ordinary_request(kind):
    assert decide(PermissionTier.TRUSTED_AUTO, Request(kind)) is Decision.ALLOW


@pytest.mark.parametrize("tier", list(PermissionTier))
@pytest.mark.parametrize("approved", [False, True])
def test_hard_block_cannot_be_overridden(tier, approved):
    request = Request(ActionKind.EXECUTE, hard_block=True, approved=approved)
    assert decide(tier, request) is Decision.DENY


def test_unknown_tier_is_rejected():
    with pytest.raises(ValueError):
        decide("yolo", Request(ActionKind.READ))  # type: ignore[arg-type]


def test_request_type_is_checked():
    with pytest.raises(ValueError):
        decide(PermissionTier.ASK, "write")  # type: ignore[arg-type]
