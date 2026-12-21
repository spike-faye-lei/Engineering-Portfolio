"""Minimal OpenAI-style SSE chunk formatter — sanitized teaching example.

The console exposes a narrow OpenAI-compatible edge. This file only shows the
wire-format shape for streaming text, tool-call deltas and a terminal chunk.
It is not the gateway implementation and contains no routing, auth, model or
cancellation logic.

Design notes illustrated here:
* one JSON object per `data:` frame, with newlines escaped by JSON encoding;
* an explicit finish_reason and optional usage on the final content chunk;
* a separate [DONE] sentinel, never mixed into model output;
* tool-call arguments stay a JSON *string* on the wire (OpenAI protocol).
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any


def _frame(payload: dict[str, Any]) -> str:
    return "data: " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n\n"


def done_frame() -> str:
    """The terminal SSE sentinel for a completed response."""
    return "data: [DONE]\n\n"


def text_delta(text: str) -> dict[str, Any]:
    return {"content": text}


def tool_call_delta(*, index: int, call_id: str, name: str, arguments_json: str) -> dict[str, Any]:
    """Build one streamed tool-call delta; arguments must already be valid JSON."""
    if index < 0:
        raise ValueError("tool-call index must be non-negative")
    try:
        json.loads(arguments_json)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("arguments_json must be valid JSON") from exc
    return {
        "tool_calls": [
            {
                "index": index,
                "id": call_id,
                "type": "function",
                "function": {"name": name, "arguments": arguments_json},
            }
        ]
    }


@dataclass(frozen=True, slots=True)
class CompletionChunk:
    completion_id: str
    model: str
    created: int
    delta: dict[str, Any]
    finish_reason: str | None = None
    usage: dict[str, int] | None = None

    def to_sse(self) -> str:
        if not self.completion_id or not self.model:
            raise ValueError("completion_id and model are required")
        if self.finish_reason is not None and self.finish_reason not in {"stop", "tool_calls", "length"}:
            raise ValueError("unsupported finish_reason")
        choice: dict[str, Any] = {"index": 0, "delta": self.delta, "finish_reason": self.finish_reason}
        payload: dict[str, Any] = {
            "id": self.completion_id,
            "object": "chat.completion.chunk",
            "created": self.created,
            "model": self.model,
            "choices": [choice],
        }
        if self.usage is not None:
            payload["usage"] = self.usage
        return _frame(payload)
