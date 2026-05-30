const BASE = '/api'  // Vite proxy → http://localhost:8000

async function req(method, path, body) {
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })
  if (res.status === 204) return null
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Request failed')
  }
  return res.json()
}

export const api = {
  // NLP pipeline
  process:            (text)                 => req('POST',   '/process',              { text }),

  // Task CRUD
  getTasks:           (params = {})          => req('GET',    '/tasks' + _qs(params)),
  getTask:            (id)                   => req('GET',    `/tasks/${id}`),
  patchTask:          (id, patch)            => req('PATCH',  `/tasks/${id}`,           patch),
  completeTask:       (id)                   => req('POST',   `/tasks/${id}/done`),
  deleteTask:         (id)                   => req('DELETE', `/tasks/${id}`),
  clearTasks:         ()                     => req('DELETE', '/tasks'),

  // Feedback
  feedback:           (task, true_priority)  => req('POST',   '/feedback',             { task, true_priority }),

  // Analytics
  analytics:          ()                     => req('GET',    '/analytics'),
  analyticsRecent:    (n = 10)               => req('GET',    `/analytics/recent?n=${n}`),
  analyticsTimeline:  ()                     => req('GET',    '/analytics/timeline'),
  analyticsTasks:     ()                     => req('GET',    '/analytics/tasks'),
  analyticsFeatures:  ()                     => req('GET',    '/analytics/features'),

  // History
  logHistory:         (task, done, ignored)  => req('POST',   '/history/log',          { task, done, ignored }),
  logHistoryBatch:    (tasks)                => req('POST',   '/history/batch',        tasks),

  // Admin
  flushAnalytics:     ()                     => req('POST',   '/admin/flush'),
  migrateToSqlite:    ()                     => req('POST',   '/admin/migrate'),
  cleanupStorage:     ()                     => req('POST',   '/admin/cleanup'),

  health:             ()                     => req('GET',    '/health'),
}

function _qs(params) {
  const s = new URLSearchParams(
    Object.entries(params).filter(([, v]) => v !== undefined && v !== null)
  ).toString()
  return s ? `?${s}` : ''
}
