import { useState } from 'react'
import { CheckCircle, Loader2 } from 'lucide-react'
import { api } from '../api'
import { levelStyle } from '../utils'

export default function FeedbackPage({ results }) {
  const [scores,   setScores]   = useState({})
  const [sent,     setSent]     = useState({})
  const [loading,  setLoading]  = useState({})
  const [retrained, setRetrained] = useState(false)

  async function submit(task) {
    const val = parseFloat(scores[task])
    if (isNaN(val) || val < 0 || val > 1) return
    setLoading(l => ({ ...l, [task]: true }))
    try {
      const res = await api.feedback(task, val)
      setSent(s => ({ ...s, [task]: true }))
      if (res.retrained) setRetrained(true)
    } finally {
      setLoading(l => ({ ...l, [task]: false }))
    }
  }

  if (!results.length) {
    return (
      <div className="max-w-xl mx-auto flex flex-col items-center justify-center py-20 gap-3 text-gray-600">
        <span className="text-5xl">🔁</span>
        <p className="text-sm">Analyze tasks in the Chat tab, then come back to correct priorities.</p>
      </div>
    )
  }

  return (
    <div className="max-w-xl mx-auto flex flex-col gap-4">
      <div className="card">
        <h2 className="font-semibold mb-1">Correct Priority Scores</h2>
        <p className="text-xs text-gray-500">
          Enter the true priority (0.0 – 1.0) for each task. The model retrains every 10 corrections.
        </p>
        {retrained && (
          <p className="mt-2 text-xs text-green-400 font-medium">✅ Model retrained with your feedback!</p>
        )}
      </div>

      {results.map((r, i) => {
        const s = levelStyle(r.priority_level)
        const done = sent[r.task]
        return (
          <div key={i} className="card flex flex-col gap-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className={`w-2 h-2 rounded-full ${s.dot}`} />
                <span className="font-medium text-sm capitalize">{r.task}</span>
              </div>
              <span className={`badge ${s.badge}`}>{r.priority_level}</span>
            </div>

            <div className="flex items-center gap-2 text-xs text-gray-500">
              <span>AI score:</span>
              <span className="font-mono text-gray-300">{r.priority_score.toFixed(3)}</span>
              <span className="ml-2 italic">{r.reason}</span>
            </div>

            {done ? (
              <div className="flex items-center gap-2 text-green-400 text-sm">
                <CheckCircle size={16} /> Feedback submitted
              </div>
            ) : (
              <div className="flex gap-2">
                <input
                  type="number" min="0" max="1" step="0.01"
                  placeholder="True priority (0–1)"
                  className="input flex-1"
                  value={scores[r.task] ?? ''}
                  onChange={e => setScores(sc => ({ ...sc, [r.task]: e.target.value }))}
                />
                <button
                  className="btn-primary flex items-center gap-1.5"
                  disabled={loading[r.task] || !scores[r.task]}
                  onClick={() => submit(r.task)}
                >
                  {loading[r.task] ? <Loader2 size={14} className="animate-spin" /> : null}
                  Submit
                </button>
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
