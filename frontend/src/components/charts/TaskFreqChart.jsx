import {
  BarChart, Bar, XAxis, YAxis, Tooltip,
  CartesianGrid, ResponsiveContainer, Cell,
} from 'recharts'
import { LEVEL_STYLES } from '../../utils'

function scoreColor(score) {
  if (score >= 0.75) return LEVEL_STYLES.CRITICAL.bar
  if (score >= 0.55) return LEVEL_STYLES.HIGH.bar
  if (score >= 0.35) return LEVEL_STYLES.MEDIUM.bar
  return LEVEL_STYLES.LOW.bar
}

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-xs space-y-1">
      <p className="font-semibold text-gray-200 capitalize">{label}</p>
      <p className="text-gray-400">Seen: <span className="text-white">{payload[0]?.value}×</span></p>
      <p className="text-gray-400">Avg score: <span className="font-mono text-yellow-400">{payload[1]?.value?.toFixed(3)}</span></p>
    </div>
  )
}

export default function TaskFreqChart({ data }) {
  if (!data?.length) return <p className="text-xs text-gray-600 py-8 text-center">No task data yet.</p>
  const top = data.slice(0, 8)

  return (
    <ResponsiveContainer width="100%" height={200}>
      <BarChart data={top} margin={{ top: 4, right: 8, bottom: 24, left: -20 }} barGap={4}>
        <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
        <XAxis dataKey="task" tick={{ fill: '#6b7280', fontSize: 10 }}
          angle={-25} textAnchor="end" interval={0} />
        <YAxis tick={{ fill: '#6b7280', fontSize: 10 }} />
        <Tooltip content={<CustomTooltip />} />
        <Bar dataKey="count" radius={[4, 4, 0, 0]} maxBarSize={28}>
          {top.map((entry, i) => (
            <Cell key={i} fill={scoreColor(entry.avg_score)} />
          ))}
        </Bar>
        <Bar dataKey="avg_score" radius={[4, 4, 0, 0]} maxBarSize={28} fill="#6366f150" />
      </BarChart>
    </ResponsiveContainer>
  )
}
