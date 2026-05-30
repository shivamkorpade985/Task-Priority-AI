import { useState } from 'react'
import { Brain, BarChart3, MessageSquare, History, Settings } from 'lucide-react'
import ChatPage      from './pages/ChatPage'
import DashboardPage from './pages/DashboardPage'
import FeedbackPage  from './pages/FeedbackPage'
import AnalyticsPage from './pages/AnalyticsPage'
import AdminPage     from './pages/AdminPage'

const TABS = [
  { id: 'chat',      label: 'Chat',      icon: MessageSquare },
  { id: 'dashboard', label: 'Dashboard', icon: BarChart3 },
  { id: 'analytics', label: 'Analytics', icon: Brain },
  { id: 'feedback',  label: 'Feedback',  icon: History },
  { id: 'admin',     label: 'Admin',     icon: Settings },
]

export default function App() {
  const [tab, setTab] = useState('chat')
  const [results, setResults] = useState([])

  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-gray-800 px-6 py-4 flex items-center gap-3">
        <span className="text-2xl">🧠</span>
        <div>
          <h1 className="font-bold text-lg leading-none">Task Priority AI</h1>
          <p className="text-xs text-gray-500 mt-0.5">NLP · Adaptive ML · SQLite</p>
        </div>
        <nav className="ml-auto flex gap-1">
          {TABS.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              onClick={() => setTab(id)}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors
                ${tab === id ? 'bg-brand text-white' : 'text-gray-400 hover:text-gray-200 hover:bg-gray-800'}`}
            >
              <Icon size={14} />
              {label}
            </button>
          ))}
        </nav>
      </header>

      <main className="flex-1 overflow-auto p-6">
        {tab === 'chat'      && <ChatPage      onResults={setResults} />}
        {tab === 'dashboard' && <DashboardPage />}
        {tab === 'analytics' && <AnalyticsPage />}
        {tab === 'feedback'  && <FeedbackPage  results={results} />}
        {tab === 'admin'     && <AdminPage />}
      </main>
    </div>
  )
}
