import { useEffect, useState, useCallback } from 'react'
import { RefreshCw } from 'lucide-react'
import { api } from '../api'
import StatCard from '../components/StatCard'
import EmptyState from '../components/EmptyState'
import { LEVEL_STYLES, fmtTime } from '../utils'
import ScoreTrendChart   from '../components/charts/ScoreTrendChart'
import LevelPieChart     from '../components/charts/LevelPieChart'
import TaskFreqChart     from '../components/charts/TaskFreqChart'
import FeatureRadarChart from '../components/charts/FeatureRadarChart'
import RecentLog         from '../components/RecentLog'

export default function AnalyticsPage() {
  const [data,    setData]    = useState(null)
  const [loading, setLoading] = useState(true)
  const [error,   setError]   = useState(null)

  const load = useCallback(async () => {
    setLoading(true); setError(null)
    try {
      const [summary, recent, timeline, tasks, features] = await Promise.all([
        api.analytics(),
        api.analyticsRecent(20),
        api.analyticsTimeline(),
        api.analyticsTasks(),
        api.analyticsFeatures(),
      ])
      setData({ summary, recent: recent.records, timeline: timeline.timeline, tasks: tasks.tasks, features })
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { load() }, [load])

  if (loading) return (
    <div className="flex items-center justify-center py-24 gap-3 text-gray-500">
      <RefreshCw size={18} className="animate-spin" /> Loading analytics…
    </div>
  )
  if (error) return (
    <div className="max-w-md mx-auto mt-16 card border-red-800 text-red-400 text-sm">{error}</div>
  )
  if (!data || data.summary.total_requests === 0)
    return <EmptyState icon="📈" message="No analytics data yet. Process some tasks in the Chat tab first." />

  const { summary, recent, timeline, tasks, features } = data

  return (
    <div className="max-w-5xl mx-auto flex flex-col gap-6">

      {/* Toolbar */}
      <div className="flex items-center justify-between">
        <h2 className="font-semibold text-gray-300">Analytics Dashboard</h2>
        <button onClick={load} className="btn-ghost flex items-center gap-1.5 text-xs">
          <RefreshCw size={13} /> Refresh
        </button>
      </div>

      {/* KPI strip */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <StatCard label="Total Requests"   value={summary.total_requests} />
        <StatCard label="Total Tasks"      value={summary.total_tasks} />
        <StatCard
          label="Avg Priority Score"
          value={summary.avg_priority_score.toFixed(3)}
          accent="text-yellow-400"
          sub={scoreLabel(summary.avg_priority_score)}
        />
        <StatCard
          label="Last Activity"
          value={fmtTime(summary.last_request) ?? '—'}
          accent="text-gray-300"
        />
      </div>

      {/* Row 1 — trend + pie */}
      <div className="grid sm:grid-cols-5 gap-4">
        <div className="card sm:col-span-3">
          <SectionTitle>Priority Score Trend</SectionTitle>
          <ScoreTrendChart data={timeline} />
        </div>
        <div className="card sm:col-span-2">
          <SectionTitle>Distribution by Level</SectionTitle>
          <LevelPieChart data={summary.by_level} />
        </div>
      </div>

      {/* Row 2 — task freq + feature radar */}
      <div className="grid sm:grid-cols-5 gap-4">
        <div className="card sm:col-span-3">
          <SectionTitle>Task Frequency &amp; Avg Score</SectionTitle>
          <TaskFreqChart data={tasks} />
        </div>
        <div className="card sm:col-span-2">
          <SectionTitle>Avg Feature Vector</SectionTitle>
          <FeatureRadarChart data={features} />
        </div>
      </div>

      {/* Row 3 — recent log */}
      <div className="card">
        <SectionTitle>Recent Requests</SectionTitle>
        <RecentLog records={recent} />
      </div>

    </div>
  )
}

function SectionTitle({ children }) {
  return <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-4">{children}</h3>
}

function scoreLabel(s) {
  if (s >= 0.75) return 'Critical avg'
  if (s >= 0.55) return 'High avg'
  if (s >= 0.35) return 'Medium avg'
  return 'Low avg'
}
