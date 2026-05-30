import { levelStyle, scoreBar } from '../utils'

export default function TaskCard({ task, time, priority_score, priority_level, reason }) {
  const s = levelStyle(priority_level)
  const pct = scoreBar(priority_score)

  return (
    <div className="card flex flex-col gap-3">
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-2 min-w-0">
          <span className={`w-2 h-2 rounded-full shrink-0 ${s.dot}`} />
          <span className="font-semibold text-sm truncate capitalize">{task}</span>
        </div>
        <span className={`badge shrink-0 ${s.badge}`}>{priority_level}</span>
      </div>

      {/* Score bar */}
      <div className="space-y-1">
        <div className="flex justify-between text-xs text-gray-500">
          <span>Priority score</span>
          <span className="font-mono">{priority_score.toFixed(3)}</span>
        </div>
        <div className="h-1.5 bg-gray-800 rounded-full overflow-hidden">
          <div
            className="h-full rounded-full transition-all duration-500"
            style={{ width: `${pct}%`, backgroundColor: s.bar }}
          />
        </div>
      </div>

      {time && (
        <p className="text-xs text-gray-400">⏰ {time}</p>
      )}
      <p className="text-xs text-gray-500 italic">{reason}</p>
    </div>
  )
}
