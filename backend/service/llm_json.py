from __future__ import annotations

import json
import re
from typing import Any


_FENCED_JSON_RE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.DOTALL | re.IGNORECASE)


def parse_llm_json(text: str) -> dict[str, Any]:
    """Parse a JSON object from common LLM response wrappers."""
    cleaned = _strip_code_fence(text.strip())
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise
        data = json.loads(cleaned[start:end + 1])

    if not isinstance(data, dict):
        raise json.JSONDecodeError("Expected JSON object", cleaned, 0)
    return data


def _strip_code_fence(text: str) -> str:
    match = _FENCED_JSON_RE.match(text)
    if match:
        return match.group(1).strip()
    return text
