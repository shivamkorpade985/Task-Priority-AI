import { useState } from 'react'
import { Database, Trash2, RefreshCw, CheckCircle, AlertTriangle } from 'lucide-react'
import { api } from '../api'
import StatCard from '../components/StatCard'

export default function AdminPage() {
  const [status, setStatus] = useState({})
  const [loading, setLoading] = useState({})

  async function action(key, fn) {
    setLoading(l => ({ ...l, [key]: true }))
    try {
      const result = await fn()
      setStatus(s => ({ ...s, [key]: { type: 'success', data: result } }))
    } catch (e) {
      setStatus(s => ({ ...s, [key]: { type: 'error', message: e.message } }))
    } finally {
      setLoading(l => ({ ...l, [key]: false }))
    }
  }

  const actions = [
    {
      key: 'migrate',
      label: 'Migrate to SQLite',
      desc: 'One-time migration from JSON files to SQLite database',
      icon: Database,
      fn: () => fetch('/admin/migrate', { method: 'POST' }).then(r => r.json()),
    },
    {
      key: 'cleanup',
      label: 'Database Info',
      desc: 'Check SQLite database size and table counts',
      icon: RefreshCw,
      fn: () => fetch('/admin/cleanup', { method: 'POST' }).then(r => r.json()),
    },
    {
      key: 'health',
      label: 'Health Check',
      desc: 'Verify API connectivity and status',
      icon: CheckCircle,
      fn: api.health,
    },
  ]

  return (
    <div className="max-w-2xl mx-auto flex flex-col gap-6">
      <div className="card">
        <h2 className="font-semibold mb-2">System Administration</h2>
        <p className="text-sm text-gray-500">
          Storage optimization tools and system diagnostics.
        </p>
      </div>

      <div className="grid gap-4">
        {actions.map(({ key, label, desc, icon: Icon, fn }) => {
          const isLoading = loading[key]
          const result = status[key]
          return (
            <div key={key} className="card">
              <div className="flex items-start gap-4">
                <div className="p-2 bg-gray-800 rounded-lg">
                  <Icon size={20} className="text-gray-400" />
                </div>
                <div className="flex-1">
                  <h3 className="font-medium text-sm">{label}</h3>
                  <p className="text-xs text-gray-500 mt-1">{desc}</p>
                  {result && (
                    <div className={`mt-2 p-2 rounded text-xs ${
                      result.type === 'success' 
                        ? 'bg-green-900/30 text-green-400 border border-green-800' 
                        : 'bg-red-900/30 text-red-400 border border-red-800'
                    }`}>
                      {result.type === 'success' ? (
                        <pre className="whitespace-pre-wrap font-mono text-xs">
                          {JSON.stringify(result.data, null, 2)}
                        </pre>
                      ) : (
                        <p>{result.message}</p>
                      )}
                    </div>
                  )}
                </div>
                <button
                  onClick={() => action(key, fn)}
                  disabled={isLoading}
                  className="btn-ghost flex items-center gap-1.5 text-xs"
                >
                  {isLoading ? (
                    <RefreshCw size={14} className="animate-spin" />
                  ) : (
                    <Icon size={14} />
                  )}
                  Run
                </button>
              </div>
            </div>
          )
        })}
      </div>

      <div className="card">
        <h3 className="text-sm font-semibold text-gray-400 mb-3">SQLite Migration</h3>
        <div className="space-y-2 text-sm text-gray-500">
          <p>✅ <strong>ACID transactions:</strong> Reliable concurrent access</p>
          <p>✅ <strong>Indexed queries:</strong> Fast filtering and sorting</p>
          <p>✅ <strong>Single file:</strong> Easy backup and deployment</p>
          <p>✅ <strong>No JSON parsing:</strong> Direct SQL queries for analytics</p>
          <p>✅ <strong>Schema validation:</strong> Type safety at database level</p>
        </div>
      </div>
    </div>
  )
}