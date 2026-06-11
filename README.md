# Mira - AI 模拟面试 Agent

Mira 是一个面向求职训练的 AI 模拟面试 Agent，围绕真实面试准备流程构建完整的 agent runtime。系统将简历、JD、GitHub 仓库、长会话上下文、语音/视频观察和跨会话记忆统一纳入同一套面试执行链路，为候选人提供从材料分析、模拟问答到复盘总结的闭环训练体验。

Mira 支持 JD 持久化、简历分析、仓库分析、文字面试、语音面试、视频面试、会话总结、上下文压缩和记忆沉淀；核心目标不是生成固定题库，而是根据候选人的背景、目标岗位和实时回答动态推进面试节奏。

## 核心能力

- **文字 / 语音 / 视频面试**：三类面试模式共用同一套 session、profile、context 和总结链路。
- **JD 分析与持久化**：`POST /api/jd/analyze` 会保存原始 JD 和结构化分析结果；前端支持历史列表、查看、删除，并可在创建面试时选择 JD。
- **简历分析**：支持上传 PDF/图片简历，保存简历内容、解析结果和分析结果，面试时可注入简历上下文。
- **GitHub 仓库分析**：异步克隆和分析仓库，保存项目分析，面试时可作为项目深挖上下文。
- **面试 runtime harness**：基于事件流记录阶段、轮次、回答评估、风险信号、记忆候选、上下文包和压缩摘要。
- **长会话上下文压缩**：超过 profile 阈值后由 `ContextCompactor` 总结旧消息，保留最近若干轮和结构化 runtime state。
- **跨会话记忆**：总结阶段和高置信 runtime signals 会写入 Markdown 记忆，用于后续面试。
- **结构化报告**：结束面试后生成总分、维度评分、阶段反馈、追问链路、风险点、训练建议和视频反馈。

## 技术栈

| 层级 | 当前实现 |
| --- | --- |
| 前端 | Vue 3 + Vite 6 + Tailwind CSS + Vue Router |
| 后端 | FastAPI + SQLAlchemy 2 + SQLite + JSONL 事件日志 |
| Agent | ReActAgent、RealtimeAgent、YAML AgentProfile、工具注册表 |
| LLM | DashScope/Qwen 为主；MiMo、DeepSeek、OpenAI Realtime adapter 保留 |
| 实时链路 | 前端 WebSocket 到后端 `/ws/voice/{session_id}`；后端桥接 DashScope/OpenAI realtime provider |
| 存储 | SQLite 元数据、JSONL session events、Markdown memory、文件简历、仓库缓存 |
| 观测 | 默认 noop；可选 Langfuse |

## 当前模型配置

模型由 `backend/config/agents/*.yaml` 控制：

- JD / 面试 / 总结 / GitHub 分析：`dashscope`，主模型 `qwen3.7-plus`，fallback `qwen3.6-flash-2026-04-16`
- 简历分析：`dashscope`，主模型 `qwen3.5-omni-plus`，fallback `qwen3.5-omni-flash`
- 实时语音/视频面试：`dashscope_realtime`，模型 `qwen3.5-omni-flash-realtime`
- MiMo provider 已接入 `https://api.xiaomimimo.com/v1`，可在 profile 中切换 provider/model

最少需要配置 `DASHSCOPE_API_KEY`。只有切到 MiMo、DeepSeek 或 OpenAI Realtime provider 时才需要对应 key。

## 快速启动

后端：

```bash
cd backend
uv sync
copy .env.example .env
uv run uvicorn api.app:app --reload --host 127.0.0.1 --port 8000
```

前端：

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 3000
```

访问 `http://127.0.0.1:3000/`。Vite 代理会把 `/api` 和 `/ws` 转发到 `http://localhost:8000`。如果后端不在 8000，可设置 `VITE_BACKEND_URL`。

## 主要流程

1. 在 `/analysis/jd` 粘贴 JD，系统调用 `jd-analyzer`，保存原文和结构化分析。
2. 在 `/analysis/resume` 上传简历，系统保存文件和解析/分析结果。
3. 在 `/analysis/github` 添加仓库，系统异步分析代码项目。
4. 在 `/interview/config` 选择面试类型、简历、JD、仓库和模式。
5. 创建 session 后进入 `/interview/:id`，文字走 SSE，语音/视频走 WebSocket。
6. 每轮回答会追加 runtime 事件：阶段变化、回答评估、记忆候选、上下文包。
7. 结束后调用 `/api/sessions/{id}/finalize`，生成报告并写入记忆。

## Runtime 架构

### 文字面试

```text
TextMode
  -> POST /api/sessions/{id}/messages
  -> 写入 user.text、interview.turn.evaluated、memory.candidate.captured
  -> ReActAgent.run()
  -> LLM streaming + tool calls
  -> GET /api/sessions/{id}/stream SSE 回放给前端
```

### 语音 / 视频面试

```text
VoiceMode
  -> WebSocket /ws/voice/{session_id}?profile=...&mode=voice|video
  -> RealtimeAgent 双泵桥接
  -> 客户端音频/视频帧 -> 后端 -> realtime provider
  -> assistant audio/transcript/tool/runtime events -> 前端
```

当前浏览器到后端使用 WebSocket，不是 WebRTC。视频模式会发送 `user.video.frame`；后端不会持久化原始图像帧，只保存清洗后的 `vision.observation.captured`，最终总结会合并为 `video_feedback`。

### 上下文与记忆

稳定上下文来自 SQLite 和 Markdown：

- 简历：`resumes.content` / `resumes.analysis_result`
- JD：`job_descriptions.content` / `job_descriptions.analysis_result`
- GitHub：`repo_analyses.result_json`
- 记忆：`storage/memory/<user_id>/...`
- 会话事件：`storage/sessions/<user_id>/<session_id>.jsonl`

运行时事件会被 `ContextBuilder` 汇总成 `Mira Runtime Context Package` 注入 system prompt。超过 token 阈值时，`ContextCompactor` 会生成 `session.compacted` 事件，并把旧对话压缩为“可继续面试”的操作性摘要。

## 数据模型

SQLite 默认路径：`backend/storage/db/app.db`。

核心表：

- `sessions`：面试 session 元数据，包含 `resume_id`、`jd_id`、`github_repo_ids`、summary 和音频统计字段。
- `resumes`：简历文件、文本、解析 JSON、分析结果。
- `job_descriptions`：JD 原文、标题、结构化分析结果。
- `repo_analyses`：GitHub 仓库分析状态与结果。

## API 速查

```text
POST   /api/sessions
GET    /api/sessions
GET    /api/sessions/{id}
GET    /api/sessions/{id}/events
POST   /api/sessions/{id}/messages
GET    /api/sessions/{id}/stream
POST   /api/sessions/{id}/finalize

POST   /api/jd/analyze
GET    /api/jd?user_id=default
GET    /api/jd/{jd_id}
DELETE /api/jd/{jd_id}

POST   /api/resumes/upload
GET    /api/resumes
GET    /api/resumes/{id}
POST   /api/resumes/{id}/analyze
DELETE /api/resumes/{id}

POST   /api/analysis
GET    /api/analysis
GET    /api/analysis/{id}

GET    /api/tasks/{id}
GET    /api/tasks/{id}/stream
POST   /api/tasks/{id}/cancel

WS     /ws/voice/{session_id}
```

## 项目结构

```text
Mira-main/
├── backend/
│   ├── agent/              # ReActAgent、RealtimeAgent、context、LLM provider
│   ├── api/                # FastAPI REST / SSE / WebSocket 路由
│   ├── config/             # settings + AgentProfile YAML
│   ├── data/               # prompts + skills
│   ├── service/            # session、runtime、vision、resume、task 业务逻辑
│   ├── storage/            # SQLite、JSONL、memory、repo、resume storage
│   ├── tool/               # 内建工具和执行器
│   ├── trace/              # Langfuse/noop tracing
│   └── tests/
├── frontend/
│   ├── src/pages/          # Home、JD、Resume、GitHub、Interview
│   ├── src/components/     # 通用、分析、面试组件
│   ├── src/composables/    # 面试配置、语音、仓库分析等逻辑
│   ├── src/api/            # REST/SSE/WebSocket API 封装
│   └── src/router/
└── docs/
    └── superpowers/plans/2026-06-10-mira-runtime-harness.md
```

## 验证

常用验证命令：

```bash
cd backend
uv run python -m pytest tests/test_jd_analysis.py -q

cd frontend
npm run build
```

已知环境差异：如果本地 `.env` 配置了 realtime key，`tests/test_integration.py::test_websocket_connection` 可能会返回 `session.started`，而旧测试期望 realtime 未配置错误。
