import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api'
import { useAuth } from '../auth'

export default function Dashboard() {
  const { user } = useAuth()
  const [recent, setRecent] = useState([])

  useEffect(() => {
    api.get('/api/history?page_size=5').then(({ data }) => setRecent(data.items)).catch(() => {})
  }, [])

  const card = 'bg-white rounded shadow p-6 hover:shadow-md block'

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Welcome, {user?.name || 'User'}</h1>
      <div className="grid md:grid-cols-2 gap-4">
        <Link to="/text" className={card}>
          <h2 className="font-semibold text-lg">📄 Text Analysis</h2>
          <p className="text-sm text-slate-500">
            Analyze readability, quality, repetition and AI-likelihood of documents.
          </p>
        </Link>
        <Link to="/code" className={card}>
          <h2 className="font-semibold text-lg">💻 Code Analysis</h2>
          <p className="text-sm text-slate-500">
            Analyze complexity, naming, structure and maintainability of source code.
          </p>
        </Link>
      </div>
      <div className="bg-white rounded shadow p-4">
        <div className="flex justify-between items-center mb-2">
          <h2 className="font-semibold">Recent analyses</h2>
          <Link to="/history" className="text-sm text-indigo-600 underline">View all</Link>
        </div>
        {recent.length === 0 && <p className="text-sm text-slate-500">No analyses yet.</p>}
        {recent.map((a) => (
          <div key={a.analysis_id} className="text-sm py-1 border-b last:border-0 flex gap-2">
            <span className="px-1 rounded bg-slate-100">{a.input_type}</span>
            <Link to={`/report/${a.analysis_id}`} className="underline flex-1 truncate">
              {a.title || a.file_name || a.analysis_id.slice(0, 8)}
            </Link>
            <span>Q {a.quality_score ?? '—'} · AI {a.ai_likelihood != null ? `${a.ai_likelihood}%` : '—'}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
