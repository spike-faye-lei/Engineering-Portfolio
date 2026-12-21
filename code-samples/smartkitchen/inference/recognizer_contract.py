"""A small recognizer contract with explicit availability and fallback state.

Sanitized teaching example, not the project's model implementation. It shows
three design choices that matter when a prediction path can degrade:

* Validate the result at the boundary (label, confidence range, source).
* Make unavailability a typed error instead of a silent empty/default result.
* When falling back, mark the returned state as degraded so the UI and logs
  can distinguish it from a normal primary result.

No model, weights, preprocessing, thresholds, ensemble graph, or training code
is included.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


class RecognitionError(RuntimeError):
    """Base error for a recognizer that cannot return a valid result."""


class RecognitionUnavailable(RecognitionError):
    """No configured recognizer could serve the request."""


@dataclass(frozen=True, slots=True)
class RecognitionResult:
    label: str
    confidence: float
    source: str
    degraded: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.label, str) or not self.label.strip():
            raise ValueError("label must be a non-empty string")
        if not isinstance(self.source, str) or not self.source.strip():
            raise ValueError("source must be a non-empty string")
        if isinstance(self.confidence, bool) or not isinstance(self.confidence, (int, float)):
            raise ValueError("confidence must be a number")
        if not 0.0 <= float(self.confidence) <= 1.0:
            raise ValueError("confidence must be between 0 and 1")

    def to_public_dict(self) -> dict[str, object]:
        """Return the deliberately small, stable subset safe for an API payload."""
        return {
            "label": self.label,
            "confidence": round(float(self.confidence), 4),
            "source": self.source,
            "degraded": bool(self.degraded),
        }


@runtime_checkable
class Recognizer(Protocol):
    name: str

    def is_available(self) -> bool: ...

    def predict(self, image: bytes) -> RecognitionResult: ...


class FallbackRecognizer:
    """Try the primary recognizer, then an explicit fallback if unavailable."""

    def __init__(self, primary: Recognizer, fallback: Recognizer | None = None) -> None:
        self.primary = primary
        self.fallback = fallback

    @staticmethod
    def _check_image(image: bytes) -> None:
        if not isinstance(image, (bytes, bytearray)) or not image:
            raise ValueError("image must be non-empty bytes")

    def predict(self, image: bytes) -> RecognitionResult:
        self._check_image(image)
        primary_error: Exception | None = None
        try:
            if self.primary.is_available():
                result = self.primary.predict(image)
                if not isinstance(result, RecognitionResult):
                    raise RecognitionError("recognizer returned an invalid result type")
                return result
        except RecognitionError as exc:
            primary_error = exc

        if self.fallback is None:
            raise RecognitionUnavailable("primary recognizer unavailable; no fallback configured") from primary_error

        try:
            if not self.fallback.is_available():
                raise RecognitionUnavailable("fallback recognizer is not available")
            result = self.fallback.predict(image)
            if not isinstance(result, RecognitionResult):
                raise RecognitionError("fallback returned an invalid result type")
            return RecognitionResult(
                label=result.label,
                confidence=result.confidence,
                source=result.source,
                degraded=True,
            )
        except RecognitionError as exc:
            raise RecognitionUnavailable("all recognizers are unavailable") from exc
