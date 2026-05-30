import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis,
  PolarRadiusAxis, Tooltip, ResponsiveContainer,
} from 'recharts'

const LABELS = {
  urgency:    'Urgency',
  importance: 'Importance',
  intent:     'Intent',
  context:    'Context',
  history:    'History',
}

const CustomTooltip = ({ active, payload }) => {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-xs">
      <p className="text-gray-400">{payload[0]?.payload?.feature}</p>
      <p className="font-mono text-indigo-400">{payload[0]?.value?.toFixed(3)}</p>
    </div>
  )
}

export default function FeatureRadarChart({ data }) {
  if (!data || !Object.keys(data).length)
    return <p className="text-xs text-gray-600 py-8 text-center">No feature data yet.</p>

  const chartData = Object.entries(data).map(([key, val]) => ({
    feature: LABELS[key] ?? key,
    value:   val,
    fullMark: 1,
  }))

  return (
    <ResponsiveContainer width="100%" height={200}>
      <RadarChart data={chartData} margin={{ top: 10, right: 20, bottom: 10, left: 20 }}>
        <PolarGrid stroke="#1f2937" />
        <PolarAngleAxis dataKey="feature"
          tick={{ fill: '#9ca3af', fontSize: 11 }} />
        <PolarRadiusAxis domain={[0, 1]} tick={false} axisLine={false} />
        <Radar dataKey="value" stroke="#6366f1" fill="#6366f1" fillOpacity={0.25}
          dot={{ r: 3, fill: '#6366f1' }} />
        <Tooltip content={<CustomTooltip />} />
      </RadarChart>
    </ResponsiveContainer>
  )
}
