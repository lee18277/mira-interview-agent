# Mira Frontend

Mira 前端是 Vue 3 + Vite 应用，提供首页、JD 分析、简历管理、GitHub 分析、面试配置、文字/语音/视频面试和面试总结页面。

## 启动

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 3000
```

构建：

```bash
npm run build
```

Vite 默认端口是 3000，`vite.config.js` 会把：

- `/api` 代理到 `VITE_BACKEND_URL`，默认 `http://localhost:8000`
- `/ws` 代理到对应 WebSocket 地址

如果后端端口不是 8000：

```bash
$env:VITE_BACKEND_URL="http://127.0.0.1:8001"
npm run dev -- --host 127.0.0.1 --port 3000
```

## 页面

| 路由 | 页面 | 说明 |
| --- | --- | --- |
| `/` | `HomePage.vue` | 产品首页 |
| `/analysis/jd` | `JdPage.vue` | JD 分析、历史、查看、删除 |
| `/analysis/resume` | `ResumePage.vue` | 简历上传、分析、管理 |
| `/analysis/github` | `GitHubListPage.vue` | 仓库分析列表 |
| `/analysis/github/:id` | `GitHubOverviewPage.vue` | 仓库概览 |
| `/analysis/github/:id/deep` | `GitHubDeepPage.vue` | 仓库深度分析 |
| `/interview` | `InterviewListPage.vue` | 面试记录 |
| `/interview/config` | `InterviewConfigPage.vue` | 创建面试：类型、简历、JD、仓库、模式 |
| `/interview/:id` | `InterviewSessionPage.vue` | 文字/语音/视频面试 |
| `/interview/:id/summary` | `InterviewSummaryPage.vue` | 面试报告 |

## 目录

```text
src/
├── api/                    # 后端 API 封装
├── assets/                 # 图片和全局样式
├── components/
│   ├── common/             # 通用 UI
│   ├── github/             # GitHub 分析组件
│   ├── interview/          # 面试组件：TextMode、VoiceMode、配置、总结
│   └── landing/            # 首页模块
├── composables/            # useVoiceInterview、useInterviewConfig、useGithubAnalysis
├── data/                   # 面试类型等静态配置
├── layouts/                # AnalysisLayout、GitHubLayout
├── pages/                  # 路由页面
├── router/                 # Vue Router
├── stores/                 # theme、tweaks
└── utils/                  # 音频、Markdown、面试事件转换
```

## API 集成

`src/api/index.js` 是统一入口。当前主要功能都走真实后端：

```js
api.analyzeJd(text, userId, title)
api.getJds(userId)
api.deleteJd(jdId)

api.uploadResume(file, userId)
api.analyzeResume(resumeId)
api.getResumes(userId)

api.analyzeGithub(url)
api.getGithubRepos()
api.getTaskStreamUrl(taskId)

api.createSession({ profileId, mode, resumeId, jdId, githubRepoIds })
api.sendSSEMessage(sessionId, text)
api.streamEvents(sessionId)
api.getVoiceWebSocketUrl(sessionId, { profileId, userId, mode })
api.finalizeSession(sessionId)
```

`mock.js` 仍保留给旧页面/本地占位使用，但 JD、简历、GitHub、session 和面试链路都已接入 FastAPI。

## 面试模式

### 文字

`TextMode.vue` 使用：

- `POST /api/sessions/{id}/messages` 触发 agent
- `GET /api/sessions/{id}/stream` 接收 SSE 事件

### 语音

`VoiceMode.vue` + `useVoiceInterview.js` 使用：

- 麦克风采集
- PCM16/base64 编码
- `WS /ws/voice/{session_id}`
- AI 音频播放、转写、打断、连接状态管理

### 视频

视频模式仍复用 `VoiceMode.vue`，在语音链路上增加摄像头帧采样：

- 前端发送 `user.video.frame`
- 后端生成 `vision.observation.captured`
- 总结阶段生成 `video_feedback`

右上角切换逻辑：

- text：显示 `语音面试`
- voice：显示 `开启摄像头`
- video：显示 `关闭摄像头`

## JD 页面当前行为

`JdPage.vue` 已改为真实持久化：

- 分析成功后保存到 `job_descriptions`
- 左侧展示 JD 历史
- 支持删除 JD
- 报告中可展开原始 JD
- 分析过程在页面内展示，不再使用遮挡式全屏弹窗

## 面试配置当前行为

`useInterviewConfig.js` 会加载：

- 简历列表
- JD 列表
- GitHub 仓库分析列表

创建 session 时会提交：

```js
{
  profileId,
  mode,
  resumeId,
  jdId,
  githubRepoIds
}
```

## 验证

```bash
npm run build
```

需要联调时，同时启动后端，然后访问 `http://127.0.0.1:3000/`。
