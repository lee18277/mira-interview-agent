from __future__ import annotations

import json
from pathlib import Path

from agent.context.skill_loader import SkillLoader
from agent.profile import AgentProfile
from api.schemas import EventType, FrontendEvent


class ContextBuilder:
    """Builds LLM context from session events and profile."""

    def __init__(self, skill_loader: SkillLoader) -> None:
        self.skill_loader = skill_loader
        self._memory_root: str = "storage/memory"

    def build_messages(
        self,
        profile: AgentProfile,
        events: list[FrontendEvent],
        current_input: str | None = None,
        resume_content: str | None = None,
        jd_context: str | None = None,
        user_id: str | None = None,
        resume_id: str | None = None,
        github_repos: list[str] | None = None,
    ) -> list[dict]:
        """Build messages list for LLM from profile and session events.

        Args:
            profile: Agent profile with prompt template and skills
            events: List of session events
            current_input: Current user input (if any)
            resume_content: Resume content to inject into system prompt
            jd_context: Target job description and analysis context
            user_id: User ID for memory lookup
            resume_id: Resume ID for memory lookup
            github_repos: List of GitHub repo analysis JSON strings

        Returns:
            List of message dicts for LLM API
        """
        messages = []

        # 1. System prompt (with resume + memory injection)
        system_prompt = self._build_system_prompt(
            profile, resume_content=resume_content,
            jd_context=jd_context,
            user_id=user_id, resume_id=resume_id,
            github_repos=github_repos,
        )
        runtime_context = self._build_runtime_context_package(events)
        if runtime_context:
            system_prompt += runtime_context
        messages.append({"role": "system", "content": system_prompt})

        # 2. Build conversation history from events
        history = self._build_history(events)
        messages.extend(history)

        # 3. Add current user input
        if current_input:
            messages.append({"role": "user", "content": current_input})

        return messages

    def _build_runtime_context_package(self, events: list[FrontendEvent]) -> str:
        """Build an interview-native context package from runtime events."""
        snapshot = self._build_runtime_context_snapshot(events)
        if not snapshot["has_runtime_context"]:
            return ""

        lines = [
            "\n\n## Mira Runtime Context Package",
            "Use this as runtime state, not as candidate-visible script.",
        ]

        latest_stage = snapshot["stage"]
        if latest_stage:
            lines.append(
                f"- Current stage: {latest_stage.get('stage')} "
                f"({latest_stage.get('label', '')})"
            )
            lines.append(f"- Answer turn index: {latest_stage.get('turn_index', 0)}")

        latest_evaluation = snapshot["last_evaluation"]
        if latest_evaluation:
            scores = latest_evaluation.get("scores", {})
            risk_flags = latest_evaluation.get("risk_flags", [])
            lines.append(f"- Last turn scores: {json.dumps(scores, ensure_ascii=False)}")
            lines.append(
                "- Active risk flags: "
                f"{', '.join(risk_flags) if risk_flags else 'none'}"
            )
            suggestion = latest_evaluation.get("follow_up_suggestion")
            if suggestion:
                lines.append(f"- Suggested next probe: {suggestion}")

        latest_compaction = snapshot["last_compaction"]
        if latest_compaction:
            summary = latest_compaction.get("summary_text", "")
            if summary:
                lines.append(f"- Long-session summary: {summary}")
            preserved_state = latest_compaction.get("preserved_state")
            if preserved_state:
                lines.append(
                    "- Preserved runtime state: "
                    f"{json.dumps(preserved_state, ensure_ascii=False)}"
                )

        consolidated_memories = snapshot["consolidated_memories"]
        if consolidated_memories:
            lines.append("- Consolidated memories:")
            for fact in consolidated_memories[-5:]:
                lines.append(f"  - {fact}")

        memory_candidates = snapshot["memory_candidates"]
        if memory_candidates:
            lines.append("- Memory candidates:")
            for candidate in memory_candidates[-5:]:
                lines.append(
                    "  - "
                    f"{candidate.get('kind', 'candidate_signal')}: "
                    f"{candidate.get('summary', '')}"
                )

        return "\n".join(lines) + "\n"

    def build_context_package_event(
        self,
        events: list[FrontendEvent],
        message_count: int,
        estimated_tokens: int,
        compacted: bool,
    ) -> FrontendEvent | None:
        """Create an observable event describing the runtime context package."""
        snapshot = self._build_runtime_context_snapshot(events)
        if not snapshot["has_runtime_context"]:
            return None

        return FrontendEvent(
            type=EventType.CONTEXT_PACKAGE_BUILT,
            payload={
                "message_count": message_count,
                "estimated_tokens": estimated_tokens,
                "compacted": compacted,
                "snapshot": snapshot,
            },
        )

    def _build_runtime_context_snapshot(
        self, events: list[FrontendEvent]
    ) -> dict:
        """Collect runtime state that should be visible to the harness."""
        latest_stage = None
        latest_evaluation = None
        latest_compaction = None
        memory_candidates = []
        consolidated_memories = []

        for event in events:
            if event.type == EventType.INTERVIEW_STAGE_CHANGED:
                latest_stage = event.payload
            elif event.type == EventType.INTERVIEW_TURN_EVALUATED:
                latest_evaluation = event.payload
            elif event.type == EventType.MEMORY_CANDIDATE_CAPTURED:
                memory_candidates.append(event.payload)
            elif event.type == EventType.MEMORY_CONSOLIDATED:
                consolidated_memories.extend(event.payload.get("facts", []))
            elif event.type == EventType.SESSION_COMPACTED:
                latest_compaction = event.payload

        has_runtime_context = any([
            latest_stage,
            latest_evaluation,
            latest_compaction,
            memory_candidates,
            consolidated_memories,
        ])

        return {
            "stage": latest_stage,
            "last_evaluation": latest_evaluation,
            "last_compaction": latest_compaction,
            "memory_candidates": memory_candidates[-5:],
            "consolidated_memories": consolidated_memories[-5:],
            "has_runtime_context": has_runtime_context,
        }

    def _build_system_prompt(
        self,
        profile: AgentProfile,
        resume_content: str | None = None,
        jd_context: str | None = None,
        user_id: str | None = None,
        resume_id: str | None = None,
        github_repos: list[str] | None = None,
    ) -> str:
        """Build the system prompt from profile, skills, resume, and memory."""
        # Read prompt template
        prompt_path = Path(profile.prompt_template)
        if prompt_path.exists():
            base_prompt = prompt_path.read_text(encoding="utf-8")
        else:
            base_prompt = f"You are {profile.id}, an AI interviewer."

        # Add skill summaries
        skill_summaries = self._get_skill_summaries(profile)
        if skill_summaries:
            base_prompt += "\n\n## Available Skills\n"
            for skill_id, summary in skill_summaries:
                base_prompt += f"- **{skill_id}**: {summary}\n"

        # Inject resume content
        if resume_content:
            base_prompt += f"\n\n## 用户简历\n{resume_content}\n"

        if jd_context:
            base_prompt += f"\n\n## Target Job Description / JD Context\n{jd_context}\n"

        # Inject GitHub repo analyses
        if github_repos:
            base_prompt += "\n\n## GitHub 仓库分析\n"
            for repo_content in github_repos:
                base_prompt += f"\n{repo_content}\n"

        # Inject memory files
        if user_id and resume_id:
            memory = self._load_memory(user_id, resume_id)
            if memory:
                base_prompt += memory

        return base_prompt

    def _load_memory(self, user_id: str, resume_id: str) -> str:
        """Load and format memory files for injection."""
        from storage.memory.store import MemoryStore

        store = MemoryStore(root_dir=self._memory_root)
        parts = []

        user_md = store.read_user(user_id)
        if user_md:
            parts.append(f"\n\n## 用户画像\n{user_md}")

        MIRA_NOTE = store.read_MIRA_NOTE(user_id, resume_id)
        if MIRA_NOTE:
            parts.append(f"\n\n## 面试官记忆\n{MIRA_NOTE}")

        real_ques = store.read_real_ques(user_id, resume_id)
        if real_ques:
            parts.append(f"\n\n## 真实面试题\n{real_ques}")

        return "".join(parts)

    def _get_skill_summaries(self, profile: AgentProfile) -> list[tuple[str, str]]:
        """Get skill summaries for the profile's skill whitelist."""
        summaries = []
        for skill_id in profile.skills:
            skill = self.skill_loader.get_skill(skill_id)
            if skill:
                summaries.append((skill_id, skill.get("description", "")))
        return summaries

    def _build_history(self, events: list[FrontendEvent]) -> list[dict]:
        """Build conversation history from session events."""
        messages = []
        current_assistant_text = ""

        for event in events:
            if event.type in (EventType.USER_TEXT, EventType.USER_TRANSCRIPT):
                text = (event.payload.get("text") or "").strip()
                if not text:
                    continue
                messages.append({
                    "role": "user",
                    "content": text,
                })
            elif event.type in (EventType.ASSISTANT_TEXT_DONE, EventType.ASSISTANT_TRANSCRIPT_DONE):
                text = event.payload.get("text", "")
                if event.payload.get("partial", False):
                    text += "\n[Response was interrupted]"
                if text:
                    messages.append({
                        "role": "assistant",
                        "content": text,
                    })
            elif event.type == EventType.TOOL_RESULT:
                # Add tool result with proper tool role
                payload = event.payload
                content = json.dumps(payload.get("data") or payload.get("error", {}))
                messages.append({
                    "role": "tool",
                    "tool_call_id": payload.get("tool_call_id", ""),
                    "content": content,
                })
            elif event.type == EventType.SESSION_COMPACTED:
                # Replace history with summary
                summary = event.payload.get("summary_text", "")
                if summary:
                    messages = [
                        {"role": "system", "content": f"Previous conversation summary:\n{summary}"}
                    ]

        return messages
