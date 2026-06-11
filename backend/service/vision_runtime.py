from __future__ import annotations

from time import time
from typing import Any

from api.schemas import EventType, FrontendEvent


_LOW_BRIGHTNESS = 0.25
_HIGH_BRIGHTNESS = 0.82
_MIN_WIDTH = 480
_MIN_HEIGHT = 270


def build_vision_observation_event(payload: dict[str, Any]) -> FrontendEvent:
    """Build a persisted, sanitized observation from a transient video frame."""
    metrics = _sanitize_metrics(payload.get("metrics"))
    signals = _derive_signals(metrics)

    observation = {
        "frame_id": str(payload.get("frame_id") or ""),
        "captured_at": str(payload.get("captured_at") or ""),
        "source": "client_video_frame",
        "image_persisted": False,
        "metrics": metrics,
        "signals": signals,
        "suggestions": _suggestions_for(signals),
    }

    return FrontendEvent(
        type=EventType.VISION_OBSERVATION_CAPTURED,
        payload=observation,
        ts=time(),
    )


def summarize_vision_observations(events: list[FrontendEvent]) -> dict[str, Any] | None:
    observations = [
        event.payload
        for event in events
        if event.type == EventType.VISION_OBSERVATION_CAPTURED
    ]
    if not observations:
        return None

    signal_counts: dict[str, int] = {}
    suggestions: list[str] = []
    for observation in observations:
        for signal in observation.get("signals", []):
            if not isinstance(signal, str) or not signal:
                continue
            signal_counts[signal] = signal_counts.get(signal, 0) + 1
        for suggestion in observation.get("suggestions", []):
            if isinstance(suggestion, str) and suggestion and suggestion not in suggestions:
                suggestions.append(suggestion)

    return {
        "observation_count": len(observations),
        "signal_counts": signal_counts,
        "suggestions": suggestions,
    }


def _sanitize_metrics(raw: Any) -> dict[str, int | float]:
    if not isinstance(raw, dict):
        return {}

    metrics: dict[str, int | float] = {}
    for key in ("width", "height"):
        value = _to_number(raw.get(key))
        if value is not None:
            metrics[key] = max(0, int(value))

    brightness = _to_number(raw.get("brightness"))
    if brightness is not None:
        metrics["brightness"] = max(0.0, min(1.0, float(brightness)))

    return metrics


def _derive_signals(metrics: dict[str, int | float]) -> list[str]:
    signals: list[str] = []

    brightness = metrics.get("brightness")
    if isinstance(brightness, int | float):
        if brightness < _LOW_BRIGHTNESS:
            signals.append("dim_lighting")
        elif brightness > _HIGH_BRIGHTNESS:
            signals.append("overexposed_lighting")

    width = metrics.get("width")
    height = metrics.get("height")
    if isinstance(width, int) and isinstance(height, int):
        if width < _MIN_WIDTH or height < _MIN_HEIGHT:
            signals.append("low_resolution")

    if not signals:
        signals.append("stable_frame")

    return signals


def _suggestions_for(signals: list[str]) -> list[str]:
    suggestions: list[str] = []
    if "dim_lighting" in signals:
        suggestions.append("Move toward a brighter front-facing light source.")
    if "overexposed_lighting" in signals:
        suggestions.append("Reduce backlight or screen brightness to keep facial detail visible.")
    if "low_resolution" in signals:
        suggestions.append("Use a larger camera capture size if available.")
    return suggestions


def _to_number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int | float):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return None
    return None
