"""Tests for the sanitized SSE wire-format example (stdlib + pytest)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from openai_sse import CompletionChunk, done_frame, text_delta, tool_call_delta  # noqa: E402


def _payload(frame: str) -> dict:
    assert frame.startswith("data: ") and frame.endswith("\n\n")
    raw = frame[len("data: "):-2]
    return json.loads(raw)


def test_text_chunk_shape_and_unicode() -> None:
    chunk = CompletionChunk(
        completion_id="chatcmpl-demo",
        model="demo-model",
        created=1700000000,
        delta=text_delta("你好，world\n"),
    )
    frame = chunk.to_sse()
    assert frame.count("\n\n") == 1
    payload = _payload(frame)
    assert payload["object"] == "chat.completion.chunk"
    assert payload["choices"] == [
        {"index": 0, "delta": {"content": "你好，world\n"}, "finish_reason": None}
    ]


def test_finish_and_usage_are_on_the_terminal_chunk() -> None:
    chunk = CompletionChunk(
        completion_id="chatcmpl-demo",
        model="demo-model",
        created=1700000000,
        delta={},
        finish_reason="stop",
        usage={"prompt_tokens": 12, "completion_tokens": 3, "total_tokens": 15},
    )
    payload = _payload(chunk.to_sse())
    assert payload["choices"][0]["finish_reason"] == "stop"
    assert payload["usage"]["total_tokens"] == 15


def test_tool_call_delta_keeps_arguments_as_a_json_string() -> None:
    args = '{"city":"北京","unit":"c"}'
    delta = tool_call_delta(index=0, call_id="call_1", name="get_weather", arguments_json=args)
    chunk = CompletionChunk(
        completion_id="chatcmpl-demo",
        model="demo-model",
        created=1700000000,
        delta=delta,
        finish_reason="tool_calls",
    )
    payload = _payload(chunk.to_sse())
    call = payload["choices"][0]["delta"]["tool_calls"][0]
    assert call["type"] == "function"
    assert call["function"]["name"] == "get_weather"
    assert isinstance(call["function"]["arguments"], str)
    assert json.loads(call["function"]["arguments"]) == {"city": "北京", "unit": "c"}


def test_invalid_tool_arguments_are_rejected() -> None:
    with pytest.raises(ValueError):
        tool_call_delta(index=0, call_id="call_1", name="x", arguments_json="{not-json")
    with pytest.raises(ValueError):
        tool_call_delta(index=-1, call_id="call_1", name="x", arguments_json="{}")


def test_done_sentinel_is_separate() -> None:
    assert done_frame() == "data: [DONE]\n\n"
    assert not done_frame().startswith("data: {")


def test_unknown_finish_reason_is_rejected() -> None:
    with pytest.raises(ValueError):
        CompletionChunk("id", "m", 1, {}, finish_reason="bogus").to_sse()
