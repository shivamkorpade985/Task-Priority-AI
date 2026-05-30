import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { LEVEL_STYLES } from '../../utils'

const ORDER = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']

const CustomTooltip = ({ active, payload }) => {
  if (!active || !payload?.length) return null
  const { name, value } = payload[0]
  return (
    <div className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-xs">
      <p className="font-semibold" style={{ color: LEVEL_STYLES[name]?.bar }}>{name}</p>
      <p className="text-gray-300">{value} task{value !== 1 ? 's' : ''}</p>
    </div>
  )
}

const renderLabel = ({ cx, cy, midAngle, innerRadius, outerRadius, percent }) => {
  if (percent < 0.05) return null
  const RADIAN = Math.PI / 180
  const r = innerRadius + (outerRadius - innerRadius) * 0.5
  const x = cx + r * Math.cos(-midAngle * RADIAN)
  const y = cy + r * Math.sin(-midAngle * RADIAN)
  return (
    <text x={x} y={y} fill="white" textAnchor="middle" dominantBaseline="central"
      fontSize={11} fontWeight={600}>
      {`${(percent * 100).toFixed(0)}%`}
    </text>
  )
}

export default function LevelPieChart({ data }) {
  const entries = ORDER
    .filter(k => data[k] > 0)
    .map(k => ({ name: k, value: data[k] }))

  if (!entries.length) return <p className="text-xs text-gray-600 py-8 text-center">No data.</p>

  return (
    <ResponsiveContainer width="100%" height={200}>
      <PieChart>
        <Pie data={entries} dataKey="value" nameKey="name"
          cx="50%" cy="50%" outerRadius={75} labelLine={false} label={renderLabel}>
          {entries.map(({ name }) => (
            <Cell key={name} fill={LEVEL_STYLES[name]?.bar ?? '#6366f1'} />
          ))}
        </Pie>
        <Tooltip content={<CustomTooltip />} />
        <Legend iconType="circle" iconSize={8}
          formatter={v => <span className="text-xs text-gray-400">{v}</span>} />
      </PieChart>
    </ResponsiveContainer>
  )
}
