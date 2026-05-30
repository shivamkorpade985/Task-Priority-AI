import { useEffect, useState, useCallback } from 'react'
import { RefreshCw, Trash2, CheckCheck, Filter } from 'lucide-react'
import { api } from '../api'
import EmptyState from '../components/EmptyState'
import { levelStyle, fmtTime } from '../utils'

const LEVELS = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']

function ScoreBar({ score, level }) {
  const s = levelStyle(level)
  return (
    <div className="h-1.5 bg-gray-800 rounded-full overflow-hidden w-full">
      <div className="h-full rounded-full transition-all duration-500"
        style={{ width: `${Math.round(score * 100)}%`, backgroundColor: s.bar }} />
    </div>
  )
}

function TaskRow({ task, onDone, onDelete }) {
  const [loading, setLoading] = useState({ done: false, delete: false })
  const s = levelStyle(task.priority_level)

  const handleDone = async () => {
    setLoading(l => ({ ...l, done: true }))
    try {
      await onDone(task.id)
    } finally {
      setLoading(l => ({ ...l, done: false }))
    }
  }

  const handleDelete = async () => {
    if (!confirm(`Delete "${task.task}"?`)) return
    setLoading(l => ({ ...l, delete: true }))
    try {
      await onDelete(task.id)
    } finally {
      setLoading(l => ({ ...l, delete: false }))
    }
  }

  return (
    <div className={`card flex flex-col gap-2 transition-opacity ${task.done ? 'opacity-40' : ''}`}>
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-center gap-2 min-w-0">
          <span className={`w-2 h-2 rounded-full shrink-0 ${s.dot}`} />
          <span className={`font-semibold text-sm capitalize truncate ${task.done ? 'line-through text-gray-500' : ''}`}>
            {task.task}
          </span>
        </div>
        <span className={`badge shrink-0 ${s.badge}`}>{task.priority_level}</span>
      </div>

      <ScoreBar score={task.priority_score} level={task.priority_level} />

      <div className="flex items-center justify-between text-xs text-gray-500 gap-2">
        <span className="font-mono">{task.priority_score.toFixed(3)}</span>
        {task.deadline && <span>⏰ {task.deadline}</span>}
        {task.reason   && <span className="italic truncate flex-1 text-right">{task.reason}</span>}
      </div>

      <div className="flex items-center justify-between pt-1 border-t border-gray-800">
        <span className="text-xs text-gray-600">
          {task.source} · {fmtTime(task.created_at) ?? '—'}
        </span>
        <div className="flex gap-1">
          {!task.done && (
            <button 
              onClick={handleDone}
              disabled={loading.done}
              className="btn-ghost text-xs px-2 py-1 flex items-center gap-1 text-green-400 border-green-800 hover:bg-green-900/30 disabled:opacity-50">
              {loading.done ? <RefreshCw size={12} className="animate-spin" /> : <CheckCheck size={12} />}
              Done
            </button>
          )}
          <button 
            onClick={handleDelete}
            disabled={loading.delete}
            className="btn-ghost text-xs px-2 py-1 flex items-center gap-1 text-red-400 border-red-900 hover:bg-red-900/30 disabled:opacity-50">
            {loading.delete ? <RefreshCw size={12} className="animate-spin" /> : <Trash2 size={12} />}
          </button>
        </div>
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const [tasks,   setTasks]   = useState([])
  const [loading, setLoading] = useState(true)
  const [filter,  setFilter]  = useState({ level: '', done: '' })
  const [error,   setError]   = useState(null)

  const load = useCallback(async () => {
    setLoading(true); setError(null)
    try {
      const params = {}
      if (filter.level) params.level = filter.level
      if (filter.done !== '') params.done = filter.done === 'true'
      setTasks(await api.getTasks(params))
    } catch (e) { setError(e.message) }
    finally { setLoading(false) }
  }, [filter])

  useEffect(() => { load() }, [load])

  async function handleDone(id) {
    try {
      await api.completeTask(id)
      setTasks(ts => ts.map(t => t.id === id ? { ...t, done: true } : t))
    } catch (e) {
      setError(`Failed to mark task as done: ${e.message}`)
    }
  }

  async function handleDelete(id) {
    try {
      await api.deleteTask(id)
      setTasks(ts => ts.filter(t => t.id !== id))
    } catch (e) {
      setError(`Failed to delete task: ${e.message}`)
    }
  }

  async function handleClearDone() {
    const done = tasks.filter(t => t.done)
    if (!confirm(`Delete ${done.length} completed task${done.length !== 1 ? 's' : ''}?`)) return
    
    try {
      await Promise.all(done.map(t => api.deleteTask(t.id)))
      setTasks(ts => ts.filter(t => !t.done))
    } catch (e) {
      setError(`Failed to clear completed tasks: ${e.message}`)
    }
  }

  const counts = LEVELS.reduce((acc, lv) => {
    acc[lv] = tasks.filter(t => t.priority_level === lv).length
    return acc
  }, {})
  const doneCount = tasks.filter(t => t.done).length

  return (
    <div className="max-w-4xl mx-auto flex flex-col gap-5">

      {/* Level summary strip */}
      <div className="grid grid-cols-4 gap-3">
        {LEVELS.map(lv => {
          const s = levelStyle(lv)
          return (
            <button key={lv} onClick={() => setFilter(f => ({ ...f, level: f.level === lv ? '' : lv }))}
              className={`card flex items-center gap-3 transition-all hover:border-gray-600
                ${filter.level === lv ? 'ring-1 ring-brand border-brand/50' : ''}`}>
              <span className={`w-3 h-3 rounded-full ${s.dot}`} />
              <div className="text-left">
                <p className="text-xs text-gray-500">{lv}</p>
                <p className="text-2xl font-bold">{counts[lv]}</p>
              </div>
            </button>
          )
        })}
      </div>

      {/* Toolbar */}
      <div className="flex items-center gap-2 flex-wrap">
        <span className="text-xs text-gray-500 mr-1"><Filter size={12} className="inline mr-1" />Filter:</span>
        {['', 'false', 'true'].map(v => (
          <button key={v} onClick={() => setFilter(f => ({ ...f, done: v }))}
            className={`btn text-xs px-3 py-1 ${filter.done === v ? 'bg-brand text-white' : 'btn-ghost'}`}>
            {v === '' ? 'All' : v === 'false' ? 'Pending' : 'Done'}
          </button>
        ))}
        <div className="ml-auto flex gap-2">
          {doneCount > 0 && (
            <button onClick={handleClearDone}
              className="btn-ghost text-xs flex items-center gap-1 text-red-400 border-red-900">
              <Trash2 size={12} /> Clear done ({doneCount})
            </button>
          )}
          <button onClick={load} className="btn-ghost text-xs flex items-center gap-1.5">
            <RefreshCw size={12} className={loading ? 'animate-spin' : ''} /> Refresh
          </button>
        </div>
      </div>

      {error && <p className="text-sm text-red-400 card border-red-900">{error}</p>}

      {/* Task grid */}
      {loading ? (
        <div className="text-center py-16 text-gray-600 text-sm">Loading tasks…</div>
      ) : tasks.length === 0 ? (
        <EmptyState icon="📋" message="No tasks found. Process some text in the Chat tab." />
      ) : (
        <div className="grid gap-3 sm:grid-cols-2">
          {tasks.map(t => (
            <TaskRow key={t.id} task={t} onDone={handleDone} onDelete={handleDelete} />
          ))}
        </div>
      )}

      {tasks.length > 0 && (
        <p className="text-xs text-gray-600 text-center">
          {tasks.length} task{tasks.length !== 1 ? 's' : ''} · {doneCount} done · {tasks.length - doneCount} pending
        </p>
      )}
    </div>
  )
}
