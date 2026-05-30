import { useState } from 'react'
import { Send, Loader2 } from 'lucide-react'
import { api } from '../api'
import TaskCard from '../components/TaskCard'
import EmptyState from '../components/EmptyState'

export default function ChatPage({ onResults }) {
  const [text, setText]       = useState('')
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError]     = useState(null)

  async function submit(e) {
    e.preventDefault()
    if (!text.trim()) return
    setLoading(true); setError(null)
    try {
      const data = await api.process(text.trim())
      setResults(data.results)
      onResults(data.results)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto flex flex-col gap-6">
      <div className="card">
        <p className="text-sm text-gray-400 mb-3">
          Describe your tasks naturally — deadlines, meetings, assignments.
        </p>
        <form onSubmit={submit} className="flex gap-2">
          <input
            className="input flex-1"
            placeholder="e.g. submit assignment tomorrow and attend meeting next week"
            value={text}
            onChange={e => setText(e.target.value)}
          />
          <button className="btn-primary flex items-center gap-2" disabled={loading || !text.trim()}>
            {loading ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
            Analyze
          </button>
        </form>
        {error && <p className="mt-3 text-sm text-red-400">⚠ {error}</p>}
      </div>

      {results.length > 0 ? (
        <div className="grid gap-3 sm:grid-cols-2">
          {results.map((r, i) => <TaskCard key={i} {...r} />)}
        </div>
      ) : (
        <EmptyState icon="💬" message="Enter a message above to extract and prioritize tasks." />
      )}
    </div>
  )
}
