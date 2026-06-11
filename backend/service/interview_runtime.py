"""Interview-native runtime policy, turn evaluation, and memory signals."""

from __future__ import annotations

import re
from typing import Any

from api.schemas import EventType, FrontendEvent
from service.interview_semantics import classify_stage, count_user_answers
from storage.memory.store import MemoryStore


_EVIDENCE_TERMS = {
    "because",
    "measured",
    "metric",
    "latency",
    "p95",
    "p99",
    "percent",
    "reduced",
    "increased",
    "tradeoff",
    "rollout",
    "root cause",
    "incident",
}

_OWNERSHIP_TERMS = {
    "lead",
    "led",
    "own",
    "owned",
    "mentor",
    "review",
    "incident",
    "collaborate",
    "stakeholder",
}

_MIN_MEMORY_CONFIDENCE = 0.7


def build_runtime_policy(events: list[FrontendEvent], profile_id: str) -> dict[str, Any]:
    """Build the interview flow policy from the existing event log."""
    turn_index = count_user_answers(events)
    stage, label = classify_stage(turn_index, profile_id)
    active_risk_flags = _collect_recent_risk_flags(events)
    max_turns = _max_turns_for_profile(profile_id)
    remaining_turn_budget = max(max_turns - turn_index, 0)

    if remaining_turn_budget <= 1 or stage == "closing_feedback":
        next_action = "close"
    elif active_risk_flags:
        next_action = "follow_up"
    elif turn_index == 0:
        next_action = "open"
    else:
        next_action = "advance_stage"

    return {
        "stage": stage,
        "label": label,
        "turn_index": turn_index,
        "max_turns": max_turns,
        "remaining_turn_budget": remaining_turn_budget,
        "next_action": next_action,
        "active_risk_flags": active_risk_flags,
        "profile_id": profile_id,
    }


def build_turn_evaluation_event(
    answer: str,
    turn_index: int,
    stage: str,
) -> FrontendEvent:
    """Create a lightweight per-turn evaluation event without an extra LLM call."""
    cleaned = _clean(answer)
    word_count = len(cleaned.split())
    evidence_hits = _count_hits(cleaned, _EVIDENCE_TERMS) + len(re.findall(r"\d", cleaned))

    technical_depth = _score_from_thresholds(word_count, [12, 30, 60, 100])
    clarity = _score_from_thresholds(_sentence_count(cleaned), [1, 2, 3, 5])
    evidence_density = min(5, max(1, evidence_hits + 1))
    relevance = 4 if word_count >= 12 else 2

    risk_flags: list[str] = []
    if word_count < 18:
        risk_flags.append("short_answer")
    if evidence_density < 3:
        risk_flags.append("thin_evidence")
    if technical_depth < 3 and "technical" in stage:
        risk_flags.append("shallow_technical_depth")

    next_action = "follow_up" if risk_flags else "advance_stage"
    follow_up_suggestion = _follow_up_for(stage, risk_flags)

    return FrontendEvent(
        type=EventType.INTERVIEW_TURN_EVALUATED,
        payload={
            "turn_index": turn_index,
            "stage": stage,
            "scores": {
                "technical_depth": technical_depth,
                "clarity": clarity,
                "relevance": relevance,
                "evidence_density": evidence_density,
            },
            "risk_flags": risk_flags,
            "next_action": next_action,
            "follow_up_suggestion": follow_up_suggestion,
            "answer_excerpt": cleaned[:240],
        },
    )


def build_memory_candidate_event(
    answer: str,
    turn_index: int,
    stage: str,
) -> FrontendEvent | None:
    """Extract a durable memory candidate from a user answer when useful."""
    cleaned = _clean(answer)
    if len(cleaned) < 24:
        return None

    kind = "candidate_signal"
    if _count_hits(cleaned, _OWNERSHIP_TERMS) >= 1:
        confidence = 0.75
    elif re.search(r"\b\d+(\.\d+)?\b|percent|%", cleaned):
        confidence = 0.7
    else:
        confidence = 0.55

    return FrontendEvent(
        type=EventType.MEMORY_CANDIDATE_CAPTURED,
        payload={
            "kind": kind,
            "turn_index": turn_index,
            "stage": stage,
            "summary": cleaned[:220],
            "confidence": confidence,
        },
    )


def build_turn_runtime_events(
    events: list[FrontendEvent],
    answer: str,
    profile_id: str,
) -> list[FrontendEvent]:
    """Build all deterministic runtime events for a newly submitted answer."""
    policy = build_runtime_policy(events, profile_id)
    evaluation_event = build_turn_evaluation_event(
        answer=answer,
        turn_index=policy["turn_index"],
        stage=policy["stage"],
    )
    memory_event = build_memory_candidate_event(
        answer=answer,
        turn_index=policy["turn_index"],
        stage=policy["stage"],
    )
    result = [evaluation_event]
    if memory_event is not None:
        result.append(memory_event)
    return result


def consolidate_memory_candidates(
    events: list[FrontendEvent],
    store: MemoryStore,
    user_id: str,
    resume_id: str | None,
    min_confidence: float = _MIN_MEMORY_CONFIDENCE,
) -> FrontendEvent | None:
    """Persist high-confidence interview memory candidates into MIRA_NOTE."""
    if not resume_id:
        return None

    existing_note = store.read_MIRA_NOTE(user_id, resume_id)
    existing_keyspace = _memory_key(existing_note)
    seen_keys = _collect_consolidated_memory_keys(events)
    added_lines: list[str] = []
    added_facts: list[str] = []
    source_turns: list[int] = []
    skipped_count = 0

    for event in events:
        if event.type != EventType.MEMORY_CANDIDATE_CAPTURED:
            continue

        payload = event.payload
        confidence = float(payload.get("confidence", 0))
        summary = _clean(payload.get("summary", ""))
        if confidence < min_confidence or not summary:
            skipped_count += 1
            continue

        key = _memory_key(summary)
        if not key or key in seen_keys or key in existing_keyspace:
            skipped_count += 1
            continue

        turn_index = int(payload.get("turn_index", 0))
        stage = payload.get("stage", "unknown_stage")
        added_facts.append(summary)
        added_lines.append(f"- [{stage} turn {turn_index}] {summary}")
        source_turns.append(turn_index)
        seen_keys.add(key)

    if not added_lines:
        return None

    merged_note = _append_runtime_memory_section(existing_note, added_lines)
    store.write_MIRA_NOTE(user_id, resume_id, merged_note)

    return FrontendEvent(
        type=EventType.MEMORY_CONSOLIDATED,
        payload={
            "user_id": user_id,
            "resume_id": resume_id,
            "added_count": len(added_lines),
            "skipped_count": skipped_count,
            "facts": added_facts,
            "source_turns": source_turns,
            "note_chars": len(merged_note),
        },
    )


def _collect_recent_risk_flags(events: list[FrontendEvent]) -> list[str]:
    flags: list[str] = []
    for event in events[-10:]:
        if event.type != EventType.INTERVIEW_TURN_EVALUATED:
            continue
        for flag in event.payload.get("risk_flags", []):
            if flag not in flags:
                flags.append(flag)
    return flags


def _collect_consolidated_memory_keys(events: list[FrontendEvent]) -> set[str]:
    keys: set[str] = set()
    for event in events:
        if event.type != EventType.MEMORY_CONSOLIDATED:
            continue
        for fact in event.payload.get("facts", []):
            key = _memory_key(str(fact))
            if key:
                keys.add(key)
    return keys


def _append_runtime_memory_section(existing_note: str, added_lines: list[str]) -> str:
    base = existing_note.rstrip()
    if not base:
        base = "# Mira Interview Memory"
    if "## Runtime Signals" not in base:
        base += "\n\n## Runtime Signals"
    return base + "\n" + "\n".join(added_lines) + "\n"


def _max_turns_for_profile(profile_id: str) -> int:
    if profile_id == "interviewer-behavior":
        return 7
    if profile_id == "interviewer-comprehensive":
        return 10
    return 8


def _clean(text: str) -> str:
    return " ".join((text or "").split())


def _memory_key(text: str) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", _clean(text).lower())


def _count_hits(text: str, terms: set[str]) -> int:
    lower = text.lower()
    return sum(1 for term in terms if term in lower)


def _sentence_count(text: str) -> int:
    parts = [p for p in re.split(r"[.!?。！？]+", text) if p.strip()]
    return max(1, len(parts))


def _score_from_thresholds(value: int, thresholds: list[int]) -> int:
    score = 1
    for threshold in thresholds:
        if value >= threshold:
            score += 1
    return min(score, 5)


def _follow_up_for(stage: str, risk_flags: list[str]) -> str:
    if "thin_evidence" in risk_flags:
        return "Ask for concrete evidence, numbers, tradeoffs, or a before/after comparison."
    if "short_answer" in risk_flags:
        return "Ask the candidate to expand with context, action, and result."
    if "technical" in stage:
        return "Ask for design tradeoffs, failure modes, and implementation details."
    if "behavioral" in stage:
        return "Ask for a concrete STAR example and the candidate's personal contribution."
    return "Ask one focused follow-up that deepens the current answer."
