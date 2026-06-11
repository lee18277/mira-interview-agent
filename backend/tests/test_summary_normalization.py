"""Tests for interview-agent summary normalization."""

from __future__ import annotations

from api.sessions import _normalize_summary_dict, _parse_summary_json


class TestSummaryNormalization:
    """Summary output should support agent-style interview reports."""

    def test_normalize_summary_preserves_interview_agent_fields(self) -> None:
        """Enhanced summaries keep scoring, coverage, and training-plan fields."""
        parsed = {
            "overview": "候选人能讲清项目主线，但系统设计权衡还可以更具体。",
            "overall_score": 84,
            "score_breakdown": {
                "technical_depth": 8,
                "problem_solving": 8,
                "communication": 7,
                "behavioral_signal": 8,
            },
            "stage_feedback": [
                {
                    "stage": "project_deep_dive",
                    "summary": "能说明项目背景和职责。",
                    "evidence": ["清楚解释了缓存方案"],
                }
            ],
            "follow_up_chain": [
                {
                    "question": "你为什么选择这个缓存方案？",
                    "intent": "验证技术取舍",
                    "signal": "能比较一致性和性能",
                }
            ],
            "next_training_plan": ["用 STAR 结构补充冲突处理案例"],
            "risk_flags": ["系统设计指标量化不足"],
            "highlights": ["项目 ownership 明确"],
            "suggestions": ["回答技术方案时补充指标和替代方案"],
            "technical_assessment": "技术基础较稳，能进入实现细节。",
            "behavioral_assessment": "表达自然，但案例结构还可加强。",
            "MIRA_NOTE": "# 面试官笔记\n- 下次继续追问系统设计",
            "user_md": "# 用户特征\n- 偏技术型表达",
        }

        summary = _normalize_summary_dict(parsed)

        assert summary["overall_score"] == 84
        assert summary["score_breakdown"]["technical_depth"] == 8
        assert summary["stage_feedback"][0]["stage"] == "project_deep_dive"
        assert summary["follow_up_chain"][0]["intent"] == "验证技术取舍"
        assert summary["next_training_plan"] == ["用 STAR 结构补充冲突处理案例"]
        assert summary["risk_flags"] == ["系统设计指标量化不足"]

    def test_parse_summary_json_backfills_enhanced_defaults(self) -> None:
        """Missing enhanced fields are backfilled with UI-friendly defaults."""
        summary = _parse_summary_json('{"overview":"完成一次模拟面试"}')

        assert summary is not None
        assert summary["overview"] == "完成一次模拟面试"
        assert summary["overall_score"] is None
        assert summary["score_breakdown"] == {}
        assert summary["stage_feedback"] == []
        assert summary["follow_up_chain"] == []
        assert summary["next_training_plan"] == []
        assert summary["risk_flags"] == []
