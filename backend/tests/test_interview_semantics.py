"""Tests for interview-native semantic helpers."""

from __future__ import annotations

from api.schemas import EventType, FrontendEvent
from service.interview_semantics import (
    build_stage_event,
    classify_stage,
    count_user_answers,
)


class TestInterviewSemantics:
    """Interview stage semantics should be derived from the existing event log."""

    def test_count_user_answers_ignores_empty_opening_trigger(self) -> None:
        """The auto-start empty message is not counted as a candidate answer."""
        events = [
            FrontendEvent(type=EventType.SESSION_STARTED, payload={}),
            FrontendEvent(type=EventType.USER_TEXT, payload={"text": ""}),
            FrontendEvent(type=EventType.ASSISTANT_TEXT_DONE, payload={"text": "你好"}),
            FrontendEvent(type=EventType.USER_TEXT, payload={"text": "我的项目是..."}),
            FrontendEvent(type=EventType.USER_TRANSCRIPT, payload={"text": "继续补充"}),
        ]

        assert count_user_answers(events) == 2

    def test_classify_stage_progresses_through_interview(self) -> None:
        """Turn count maps to a compact interview stage model."""
        assert classify_stage(turn_index=0, profile_id="interviewer-technical") == (
            "opening",
            "开场校准",
        )
        assert classify_stage(turn_index=1, profile_id="interviewer-technical") == (
            "project_deep_dive",
            "项目深挖",
        )
        assert classify_stage(turn_index=4, profile_id="interviewer-technical") == (
            "technical_deep_dive",
            "技术追问",
        )
        assert classify_stage(turn_index=7, profile_id="interviewer-technical") == (
            "closing_feedback",
            "收束反馈",
        )
        assert classify_stage(turn_index=5, profile_id="interviewer-behavior") == (
            "behavioral_signal",
            "行为信号",
        )

    def test_build_stage_event_uses_existing_events(self) -> None:
        """Stage events include turn index, profile, and a user-facing label."""
        events = [
            FrontendEvent(type=EventType.USER_TEXT, payload={"text": "回答 1"}),
            FrontendEvent(type=EventType.USER_TEXT, payload={"text": "回答 2"}),
        ]

        event = build_stage_event(events, profile_id="interviewer-comprehensive")

        assert event.type == EventType.INTERVIEW_STAGE_CHANGED
        assert event.payload == {
            "stage": "project_deep_dive",
            "label": "项目深挖",
            "turn_index": 2,
            "profile_id": "interviewer-comprehensive",
        }
