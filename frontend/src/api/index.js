/**
 * API service layer
 * Main product flows use the FastAPI backend. mock.js is kept for legacy/local placeholders.
 */

import { mockAdapter } from './mock.js'

// Mock adapter for non-GitHub endpoints
async function mockRequest(path, options = {}) {
  await new Promise((r) => setTimeout(r, 2000))
  return mockAdapter(path, options)
}

// Real API call to FastAPI backend
export async function parseApiResponse(res) {
  if (res.status === 204 || res.status === 205) {
    return null
  }

  const contentType = res.headers.get('content-type') || ''
  if (contentType.includes('application/json')) {
    return res.json()
  }

  const text = await res.text()
  if (!text.trim()) {
    return null
  }

  try {
    return JSON.parse(text)
  } catch {
    return text
  }
}

async function realRequest(path, options = {}) {
  const res = await fetch(`/api${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const body = await parseApiResponse(res).catch(() => null)
    const detail = body?.detail || `API error: ${res.status}`
    throw new Error(detail)
  }
  return parseApiResponse(res)
}

export const api = {
  // GitHub analysis (real backend)
  analyzeGithub(url) {
    return realRequest('/analysis', {
      method: 'POST',
      body: JSON.stringify({ repo_url: url }),
    })
  },

  getGithubRepos() {
    return realRequest('/analysis')
  },

  getGithubRepo(id) {
    return realRequest(`/analysis/${id}`)
  },

  getGithubDeep(id) {
    return realRequest(`/analysis/${id}`)
  },

  // Task progress (real backend)
  getTaskStatus(taskId) {
    return realRequest(`/tasks/${taskId}`)
  },

  getTaskStreamUrl(taskId) {
    return `/api/tasks/${taskId}/stream`
  },

  // JD analysis (real backend)
  analyzeJd(text, userId = 'default', title = null) {
    return realRequest('/jd/analyze', {
      method: 'POST',
      body: JSON.stringify({ text, user_id: userId, title }),
    })
  },

  getJds(userId = 'default') {
    return realRequest(`/jd?user_id=${encodeURIComponent(userId)}`)
  },

  getJd(jdId) {
    return realRequest(`/jd/${jdId}`)
  },

  deleteJd(jdId) {
    return realRequest(`/jd/${jdId}`, { method: 'DELETE' })
  },

  // Resume CRUD (real backend)
  getResumes(userId = 'default') {
    return realRequest(`/resumes?user_id=${encodeURIComponent(userId)}`)
  },

  getResume(resumeId) {
    return realRequest(`/resumes/${resumeId}`)
  },

  async uploadResume(file, userId = 'default') {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('user_id', userId)
    const res = await fetch('/api/resumes/upload', {
      method: 'POST',
      body: formData,
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: `Upload failed: ${res.status}` }))
      throw new Error(err.detail || `Upload failed: ${res.status}`)
    }
    return res.json()
  },

  deleteResume(resumeId) {
    return realRequest(`/resumes/${resumeId}`, { method: 'DELETE' })
  },

  analyzeResume(resumeId, force = false) {
    return realRequest(`/resumes/${resumeId}/analyze?force=${force}`, {
      method: 'POST',
    })
  },

  // Interview sessions (real backend)
  createSession({ profileId, mode = 'text', resumeId = null, jdId = null, githubRepoIds = [] }) {
    return realRequest('/sessions', {
      method: 'POST',
      body: JSON.stringify({
        profile_id: profileId,
        mode,
        resume_id: resumeId,
        jd_id: jdId,
        github_repo_ids: githubRepoIds,
      }),
    })
  },

  getSessions({ userId = 'default', status = null, profileId = null } = {}) {
    const params = new URLSearchParams({ user_id: userId })
    if (status) params.set('status', status)
    if (profileId) params.set('profile_id', profileId)
    return realRequest(`/sessions?${params.toString()}`)
  },

  getSession(sessionId) {
    return realRequest(`/sessions/${sessionId}`)
  },

  pauseSession(sessionId) {
    return realRequest(`/sessions/${sessionId}/pause`, {
      method: 'POST',
    })
  },

  deleteSession(sessionId) {
    return realRequest(`/sessions/${sessionId}`, {
      method: 'DELETE',
    })
  },

  getSessionEvents(sessionId) {
    return realRequest(`/sessions/${sessionId}/events`)
  },

  sendSSEMessage(sessionId, text) {
    return realRequest(`/sessions/${sessionId}/messages`, {
      method: 'POST',
      body: JSON.stringify({ text }),
    })
  },

  streamEvents(sessionId) {
    return new EventSource(`/api/sessions/${sessionId}/stream`)
  },

  finalizeSession(sessionId) {
    return realRequest(`/sessions/${sessionId}/finalize`, {
      method: 'POST',
    })
  },

  getVoiceWebSocketUrl(sessionId, { profileId, userId = 'default', mode = 'voice' } = {}) {
    const params = new URLSearchParams({
      profile: profileId,
      user_id: userId,
      mode,
    })
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    return `${protocol}//${window.location.host}/ws/voice/${sessionId}?${params.toString()}`
  },
}
