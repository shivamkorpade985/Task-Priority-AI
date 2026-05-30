import { useState } from 'react'
import { ChevronDown, ChevronRight } from 'lucide-react'
import { fmtTime, levelStyle } from '../utils'

function TaskPill({ task, priority_score, priority_level }) {
  const s = levelStyle(priority_level)
  return (
    <span className={`badge ${s.badge} gap-1.5`}>
      <span className={`w-1.5 h-1.5 rounded-full ${s.dot}`} />
      <span className="capitalize">{task}</span>
      <span className="font-mono opacity-70">{priority_score?.toFixed(2)}</span>
    </span>
  )
}

function LogRow({ record }) {
  const [open, setOpen] = useState(false)
  const outputs = record.output ?? []

  return (
    <div className="border-b border-gray-800 last:border-0">
      <button
        onClick={() => setOpen(o => !o)}
        className="w-full flex items-start gap-3 py-3 text-left hover:bg-gray-800/40 px-2 rounded-lg transition-colors"
      >
        <span className="mt-0.5 text-gray-600 shrink-0">
          {open ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
        </span>
        <p className="text-sm text-gray-300 flex-1 truncate">{record.input}</p>
        <span className="text-xs text-gray-600 shrink-0">{fmtTime(record.timestamp)}</span>
        <span className="text-xs text-gray-600 shrink-0">{outputs.length} task{outputs.length !== 1 ? 's' : ''}</span>
      </button>

      {open && (
        <div className="pb-3 px-7 flex flex-wrap gap-2">
          {outputs.map((o, i) => <TaskPill key={i} {...o} />)}
          {outputs.length === 0 && <p className="text-xs text-gray-600">No output recorded.</p>}
        </div>
      )}
    </div>
  )
}

export default function RecentLog({ records }) {
  if (!records?.length)
    return <p className="text-xs text-gray-600 py-6 text-center">No requests logged yet.</p>

  return (
    <div>
      {[...records].reverse().map((r, i) => <LogRow key={i} record={r} />)}
    </div>
  )
}
