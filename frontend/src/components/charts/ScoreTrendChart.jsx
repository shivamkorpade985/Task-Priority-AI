import {
  LineChart, Line, XAxis, YAxis, Tooltip,
  CartesianGrid, ResponsiveContainer, ReferenceLine,
} from 'recharts'

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-xs">
      <p className="text-gray-400 mb-1">{label}</p>
      <p className="text-indigo-400 font-mono">score: {payload[0]?.value?.toFixed(3)}</p>
      <p className="text-gray-500">tasks: {payload[1]?.value}</p>
    </div>
  )
}

export default function ScoreTrendChart({ data }) {
  if (!data?.length) return <Empty />
  return (
    <ResponsiveContainer width="100%" height={200}>
      <LineChart data={data} margin={{ top: 4, right: 8, bottom: 0, left: -20 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
        <XAxis dataKey="timestamp" tick={{ fill: '#6b7280', fontSize: 10 }}
          tickFormatter={v => v.slice(5)} interval="preserveStartEnd" />
        <YAxis domain={[0, 1]} tick={{ fill: '#6b7280', fontSize: 10 }} />
        <Tooltip content={<CustomTooltip />} />
        <ReferenceLine y={0.75} stroke="#ef444440" strokeDasharray="4 2" />
        <ReferenceLine y={0.55} stroke="#f9731640" strokeDasharray="4 2" />
        <ReferenceLine y={0.35} stroke="#eab30840" strokeDasharray="4 2" />
        <Line type="monotone" dataKey="avg_score" stroke="#6366f1"
          strokeWidth={2} dot={{ r: 3, fill: '#6366f1' }} activeDot={{ r: 5 }} />
        <Line type="monotone" dataKey="task_count" stroke="#374151"
          strokeWidth={1} dot={false} yAxisId={0} />
      </LineChart>
    </ResponsiveContainer>
  )
}

function Empty() {
  return <p className="text-xs text-gray-600 py-8 text-center">No trend data yet.</p>
}
