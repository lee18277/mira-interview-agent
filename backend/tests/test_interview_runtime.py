"""Tests for Mira's interview-native runtime policy and turn signals."""

from __future__ import annotations

from pathlib import Path

from api.schemas import EventType, FrontendEvent
from service.interview_runtime import (
    build_memory_candidate_event,
    build_runtime_policy,
    build_turn_evaluation_event,
    consolidate_memory_candidates,
)
from storage.memory.store import MemoryStore


class TestInterviewRuntimePolicy:
    """The runtime should decide interview flow outside prompt text."""

    def test_policy_tracks_stage_budget_and_next_action(self) -> None:
        events = [
            FrontendEvent(type=EventType.USER_TEXT, payload={"text": "I built a search service."}),
            FrontendEvent(type=EventType.USER_TEXT, payload={"text": "It used Redis and Postgres."}),
            FrontendEvent(type=EventType.INTERVIEW_TURN_EVALUATED, payload={"risk_flags": ["thin_evidence"]}),
        ]

        policy = build_runtime_policy(events, profile_id="interviewer-technical")

        assert policy["stage"] == "project_deep_dive"
        assert policy["turn_index"] == 2
        assert policy["remaining_turn_budget"] > 0
        assert policy["next_action"] == "follow_up"
        assert "thin_evidence" in policy["active_risk_flags"]

    def test_turn_evaluation_event_scores_answer_and_suggests_follow_up(self) -> None:
        event = build_turn_evaluation_event(
            answer=(
                "I reduced latency by 40 percent by adding Redis caching, "
                "then measured p95 before and after the rollout."
            ),
            turn_index=3,
            stage="technical_deep_dive",
        )

        assert event.type == EventType.INTERVIEW_TURN_EVALUATED
        assert event.payload["turn_index"] == 3
        assert event.payload["scores"]["evidence_density"] >= 3
        assert event.payload["next_action"] in {"follow_up", "advance_stage"}

    def test_memory_candidate_event_extracts_candidate_signal(self) -> None:
        event = build_memory_candidate_event(
            answer="I often lead incident reviews and mentor junior engineers.",
            turn_index=4,
            stage="behavioral_signal",
        )

        assert event.type == EventType.MEMORY_CANDIDATE_CAPTURED
        assert event.payload["kind"] == "candidate_signal"
        assert event.payload["turn_index"] == 4
        assert "mentor" in event.payload["summary"].lower()

    def test_consolidates_high_confidence_memory_candidates(
        self, tmp_path: Path
    ) -> None:
        store = MemoryStore(root_dir=str(tmp_path / "memory"))
        events = [
            FrontendEvent(
                type=EventType.MEMORY_CANDIDATE_CAPTURED,
                payload={
                    "kind": "candidate_signal",
                    "turn_index": 2,
                    "stage": "project_deep_dive",
                    "summary": "Led Redis incident review and reduced p95 latency by 35 percent.",
                    "confidence": 0.82,
                },
            )
        ]

        event = consolidate_memory_candidates(
            events=events,
            store=store,
            user_id="user-1",
            resume_id="resume-1",
        )

        assert event is not None
        assert event.type == EventType.MEMORY_CONSOLIDATED
        assert event.payload["added_count"] == 1
        note = store.read_MIRA_NOTE("user-1", "resume-1")
        assert "Led Redis incident review" in note
        assert "turn 2" in note

    def test_consolidation_skips_duplicate_or_low_confidence_candidates(
        self, tmp_path: Path
    ) -> None:
        store = MemoryStore(root_dir=str(tmp_path / "memory"))
        store.write_MIRA_NOTE(
            "user-1",
            "resume-1",
            "- [project_deep_dive turn 2] Led Redis incident review.",
        )
        events = [
            FrontendEvent(
                type=EventType.MEMORY_CANDIDATE_CAPTURED,
                payload={
                    "turn_index": 2,
                    "stage": "project_deep_dive",
                    "summary": "Led Redis incident review.",
                    "confidence": 0.82,
                },
            ),
            FrontendEvent(
                type=EventType.MEMORY_CANDIDATE_CAPTURED,
                payload={
                    "turn_index": 3,
                    "stage": "technical_deep_dive",
                    "summary": "Maybe has some unclear systems exposure.",
                    "confidence": 0.55,
                },
            ),
        ]

        event = consolidate_memory_candidates(
            events=events,
            store=store,
            user_id="user-1",
            resume_id="resume-1",
        )

        assert event is None
        note = store.read_MIRA_NOTE("user-1", "resume-1")
        assert note.count("Led Redis incident review") == 1
