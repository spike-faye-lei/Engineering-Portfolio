"""Tests for the sanitized recognizer-contract example (stdlib + pytest)."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recognizer_contract import (  # noqa: E402
    FallbackRecognizer,
    RecognitionError,
    RecognitionResult,
    RecognitionUnavailable,
)


class FakeRecognizer:
    def __init__(self, name: str, *, available: bool = True, result=None, error: Exception | None = None):
        self.name = name
        self.available = available
        self._result = result
        self._error = error
        self.calls = 0

    def is_available(self) -> bool:
        return self.available

    def predict(self, image: bytes) -> RecognitionResult:
        self.calls += 1
        if self._error is not None:
            raise self._error
        return self._result


def test_result_validates_and_rounds_confidence() -> None:
    result = RecognitionResult(label="apple", confidence=0.98654, source="fake-primary")
    assert result.to_public_dict() == {
        "label": "apple",
        "confidence": 0.9865,
        "source": "fake-primary",
        "degraded": False,
    }


@pytest.mark.parametrize("confidence", [-0.01, 1.01, float("nan"), True, "0.9"])
def test_invalid_confidence_is_rejected(confidence) -> None:
    with pytest.raises(ValueError):
        RecognitionResult(label="apple", confidence=confidence, source="fake")


def test_primary_result_is_returned_without_degraded_flag() -> None:
    primary = FakeRecognizer("primary", result=RecognitionResult("apple", 0.9, "primary"))
    fallback = FakeRecognizer("fallback", result=RecognitionResult("pear", 0.8, "fallback"))
    result = FallbackRecognizer(primary, fallback).predict(b"fake-image")
    assert result.label == "apple"
    assert result.degraded is False
    assert fallback.calls == 0


def test_primary_error_uses_fallback_and_marks_degraded() -> None:
    primary = FakeRecognizer("primary", error=RecognitionError("model file missing"))
    fallback = FakeRecognizer("fallback", result=RecognitionResult("pear", 0.8, "fallback"))
    result = FallbackRecognizer(primary, fallback).predict(b"fake-image")
    assert result.label == "pear"
    assert result.source == "fallback"
    assert result.degraded is True
    assert primary.calls == 1 and fallback.calls == 1


def test_unavailable_primary_does_not_call_predict() -> None:
    primary = FakeRecognizer("primary", available=False, error=AssertionError("must not be called"))
    fallback = FakeRecognizer("fallback", result=RecognitionResult("pear", 0.8, "fallback"))
    result = FallbackRecognizer(primary, fallback).predict(b"fake-image")
    assert result.degraded is True
    assert primary.calls == 0


def test_no_fallback_raises_typed_error() -> None:
    primary = FakeRecognizer("primary", available=False)
    with pytest.raises(RecognitionUnavailable):
        FallbackRecognizer(primary).predict(b"fake-image")


def test_all_unavailable_raises_typed_error() -> None:
    primary = FakeRecognizer("primary", available=False)
    fallback = FakeRecognizer("fallback", available=False)
    with pytest.raises(RecognitionUnavailable):
        FallbackRecognizer(primary, fallback).predict(b"fake-image")


def test_empty_image_is_rejected() -> None:
    primary = FakeRecognizer("primary", result=RecognitionResult("apple", 0.9, "primary"))
    with pytest.raises(ValueError):
        FallbackRecognizer(primary).predict(b"")


def test_result_type_is_checked() -> None:
    primary = FakeRecognizer("primary", result={"label": "apple"})
    with pytest.raises(RecognitionUnavailable):
        FallbackRecognizer(primary).predict(b"fake-image")
