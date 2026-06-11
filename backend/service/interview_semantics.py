from __future__ import annotations

from api.schemas import EventType, FrontendEvent


def count_user_answers(events: list[FrontendEvent]) -> int:
    """Count non-empty candidate answers from the persisted event log."""
    count = 0
    for event in events:
        if event.type not in (EventType.USER_TEXT, EventType.USER_TRANSCRIPT):
            continue
        text = (event.payload.get("text") or "").strip()
        if text:
            count += 1
    return count


def classify_stage(turn_index: int, profile_id: str) -> tuple[str, str]:
    """Map the current answer count to a compact interview stage."""
    if turn_index <= 0:
        return "opening", "开场校准"
    if profile_id == "interviewer-behavior":
        if turn_index <= 2:
            return "experience_probe", "经历校准"
        if turn_index <= 5:
            return "behavioral_signal", "行为信号"
        return "closing_feedback", "收束反馈"
    if turn_index <= 3:
        return "project_deep_dive", "项目深挖"
    if turn_index <= 6:
        return "technical_deep_dive", "技术追问"
    return "closing_feedback", "收束反馈"


def build_stage_event(
    events: list[FrontendEvent],
    profile_id: str,
) -> FrontendEvent:
    """Build a stage event from existing session history."""
    turn_index = count_user_answers(events)
    stage, label = classify_stage(turn_index, profile_id)
    return FrontendEvent(
        type=EventType.INTERVIEW_STAGE_CHANGED,
        payload={
            "stage": stage,
            "label": label,
            "turn_index": turn_index,
            "profile_id": profile_id,
        },
    )
