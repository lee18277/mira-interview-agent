# Mira Backend

Mira 后端是 FastAPI + Agent runtime。它负责 JD/简历/仓库分析、面试 session 管理、文字 SSE、语音/视频 WebSocket、上下文压缩、结构化报告和记忆写入。

## 启动

```bash
cd backend
uv sync
copy .env.example .env
uv run uvicorn api.app:app --reload --host 127.0.0.1 --port 8000
```

`.env` 至少配置：

```env
DASHSCOPE_API_KEY=
TRACER=noop
SQLITE_PATH=storage/db/app.db
JSONL_ROOT=storage/sessions
RESUME_ROOT=storage/resumes
MEMORY_ROOT=storage/memory
```

`MIMO_API_KEY`、`DEEPSEEK_API_KEY`、`OPENAI_API_KEY` 只在对应 provider 被 profile 使用时需要。

## 当前模型与 Profile

Profile 位于 `config/agents/`。

| Profile | 用途 | Provider / Model |
| --- | --- | --- |
| `interviewer-technical` | 技术面试 | `dashscope` / `qwen3.7-plus`，fallback `qwen3.6-flash-2026-04-16` |
| `interviewer-behavior` | 行为面试 | `dashscope` / `qwen3.7-plus`，fallback `qwen3.6-flash-2026-04-16` |
| `interviewer-comprehensive` | 综合面试 | `dashscope` / `qwen3.7-plus`，fallback `qwen3.6-flash-2026-04-16` |
| `jd-analyzer` | JD 分析 | `dashscope` / `qwen3.7-plus`，fallback `qwen3.6-flash-2026-04-16` |
| `resume-analyzer` | 简历多模态分析 | `dashscope` / `qwen3.5-omni-plus`，fallback `qwen3.5-omni-flash` |
| `repo-analyzer` | GitHub 仓库分析 | `dashscope` / `qwen3.7-plus`，fallback `qwen3.6-flash-2026-04-16` |
| `summary-generator` | 面试报告 | `dashscope` / `qwen3.7-plus`，fallback `qwen3.6-flash-2026-04-16` |
| `mid-summary-injector` | 实时会话中段摘要 | `dashscope` / `qwen3.6-flash-2026-04-16` |

三个 interviewer profile 还配置了 realtime：

```yaml
realtime:
  provider: dashscope_realtime
  model: qwen3.5-omni-flash-realtime
```

## API

### Session / Interview

```text
POST   /api/sessions
GET    /api/sessions
GET    /api/sessions/{id}
GET    /api/sessions/{id}/events
POST   /api/sessions/{id}/messages
GET    /api/sessions/{id}/stream
POST   /api/sessions/{id}/finalize
WS     /ws/voice/{session_id}
```

`POST /api/sessions` 支持：

```json
{
  "profile_id": "interviewer-comprehensive",
  "mode": "text",
  "resume_id": "...",
  "jd_id": "...",
  "github_repo_ids": ["..."],
  "user_id": "default"
}
```

### JD

```text
POST   /api/jd/analyze
GET    /api/jd?user_id=default
GET    /api/jd/{jd_id}
DELETE /api/jd/{jd_id}
```

`POST /api/jd/analyze` 会调用 `jd-analyzer`，并保存原始 JD、标题和结构化分析结果到 `job_descriptions`。

### Resume

```text
POST   /api/resumes/upload
GET    /api/resumes
GET    /api/resumes/{id}
POST   /api/resumes/{id}/analyze
DELETE /api/resumes/{id}
```

### GitHub / Task

```text
POST   /api/analysis
GET    /api/analysis
GET    /api/analysis/{id}
GET    /api/tasks/{id}
GET    /api/tasks/{id}/stream
POST   /api/tasks/{id}/cancel
```

## Runtime 设计

### ReActAgent

文字模式使用 `agent/loop.py`。每次用户输入会：

1. 写入 `user.text`。
2. 基于 `service/interview_runtime.py` 生成阶段、回答质量、风险信号和记忆候选事件。
3. 由 `ContextBuilder` 组合 profile prompt、简历、JD、仓库、记忆、runtime context package 和历史消息。
4. 超过阈值时由 `ContextCompactor` 压缩旧消息并写入 `session.compacted`。
5. 流式返回 `assistant.text.delta`、工具事件和 `assistant.text.done`。

### RealtimeAgent

语音/视频模式使用 `agent/realtime_agent.py`。浏览器连接后端 `WS /ws/voice/{session_id}`，后端再桥接 realtime provider。当前不是浏览器直连 WebRTC。

支持事件：

- `user.audio.chunk`
- `user.video.frame`
- `assistant.audio.delta`
- `assistant.transcript.delta`
- `assistant.transcript.done`
- `vision.observation.captured`
- `ai.interrupted`
- `system.context_refreshed`

视频模式只保存结构化观察结果，不保存原始帧。

## 存储

| 内容 | 默认位置 |
| --- | --- |
| SQLite | `storage/db/app.db` |
| Session JSONL | `storage/sessions/<user_id>/<session_id>.jsonl` |
| Resume 文件 | `storage/resumes` |
| Repo 克隆/缓存 | `storage/repo` |
| 记忆 Markdown | `storage/memory` |

SQLite 表：

- `sessions`
- `resumes`
- `job_descriptions`
- `repo_analyses`

记忆文件：

```text
storage/memory/<user_id>/user.md
storage/memory/<user_id>/<resume_id>/MIRA_NOTE.md
storage/memory/<user_id>/<resume_id>/REAL_QUES.md
```

## 事件协议

关键 `FrontendEvent.type`：

```text
session.started
session.compacted
interview.stage.changed
interview.turn.evaluated
interview.report.ready
memory.candidate.captured
memory.consolidated
context.package.built
user.text
user.transcript
user.audio.chunk
user.video.frame
vision.observation.captured
assistant.text.delta
assistant.text.done
assistant.audio.delta
assistant.transcript.delta
assistant.transcript.done
tool.call.start
tool.call.end
tool.result
turn.done
error
```

## 工具

内建工具位于 `tool/builtins/`：

- `read_resume`
- `query_github_analysis`
- `read_skill`
- `clone_repo`
- `list_directory`
- `read_file`
- `search_code`
- `save_repo_analysis`
- `save_real_question`

## 验证

```bash
uv run python -m pytest tests/test_jd_analysis.py -q
uv run python -m pytest tests/test_context.py tests/test_db_models.py -q
```

全量测试可用：

```bash
uv run python -m pytest -q
```

如果本地配置了 realtime API key，旧的 WebSocket integration 测试可能和“未配置 realtime”的断言不一致。
