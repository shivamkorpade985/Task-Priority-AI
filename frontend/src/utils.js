export const LEVEL_STYLES = {
  CRITICAL: { badge: 'bg-red-500/20 text-red-400 border border-red-500/30',    dot: 'bg-red-500',    bar: '#ef4444' },
  HIGH:     { badge: 'bg-orange-500/20 text-orange-400 border border-orange-500/30', dot: 'bg-orange-500', bar: '#f97316' },
  MEDIUM:   { badge: 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/30', dot: 'bg-yellow-400', bar: '#eab308' },
  LOW:      { badge: 'bg-green-500/20 text-green-400 border border-green-500/30',  dot: 'bg-green-500',  bar: '#22c55e' },
}

export function levelStyle(level) {
  return LEVEL_STYLES[level] ?? LEVEL_STYLES.LOW
}

export function scoreBar(score) {
  return Math.round(score * 100)
}

export function fmtTime(ts) {
  if (!ts) return null
  return new Date(ts).toLocaleString(undefined, {
    month: 'short', day: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}
