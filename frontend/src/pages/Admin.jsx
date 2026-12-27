import { useEffect, useState } from 'react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from 'recharts'
import api, { errMsg } from '../api'

const COLORS = ['#6366f1', '#22c55e']

export default function Admin() {
  const [stats, setStats] = useState(null)
  const [users, setUsers] = useState([])
  const [logs, setLogs] = useState([])
  const [error, setError] = useState('')

  const load = async () => {
    try {
      const [{ data: s }, { data: u }, { data: l }] = await Promise.all([
        api.get('/api/admin/stats'),
        api.get('/api/admin/users?page_size=50'),
        api.get('/api/admin/audit-logs?page_size=20'),
      ])
      setStats(s)
      setUsers(u)
      setLogs(l)
    } catch (e) {
      setError(errMsg(e, 'Could not load admin data'))
    }
  }

  useEffect(() => { load() }, [])

  const setStatus = async (id, status) => {
    await api.patch(`/api/admin/users/${id}/status`, { status })
    load()
  }

  if (error) return <p className="text-red-600">{error}</p>
  if (!stats) return <p>Loading…</p>

  const cards = [
    ['Users', stats.total_users], ['Active', stats.active_users],
    ['Blocked', stats.blocked_users], ['Logins', stats.total_logins],
    ['Analyses', stats.total_analyses], ['Text', stats.text_analyses],
    ['Code', stats.code_analyses], ['Transforms', stats.total_transformations],
    ['Tests', stats.total_verification_tests], ['Attempts', stats.total_attempts],
    ['Avg score', stats.avg_understanding_score ?? '—'],
  ]

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Admin Dashboard</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {cards.map(([k, v]) => (
          <div key={k} className="bg-white rounded shadow p-3 text-center">
            <div className="text-2xl font-bold">{v}</div>
            <div className="text-xs text-slate-500">{k}</div>
          </div>
        ))}
      </div>

      <div className="grid md:grid-cols-2 gap-3">
        <div className="bg-white rounded shadow p-4">
          <h2 className="font-semibold mb-2">Analyses per day</h2>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={stats.analyses_per_day}>
              <XAxis dataKey="date" tick={{ fontSize: 10 }} />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="count" fill="#6366f1" />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="bg-white rounded shadow p-4">
          <h2 className="font-semibold mb-2">Text vs code</h2>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie data={[
                { name: 'Text', value: stats.text_analyses },
                { name: 'Code', value: stats.code_analyses },
              ]} dataKey="value" nameKey="name" outerRadius={80} label>
                {[0, 1].map((i) => <Cell key={i} fill={COLORS[i]} />)}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="bg-white rounded shadow p-4">
        <h2 className="font-semibold mb-2">Users</h2>
        {users.map((u) => (
          <div key={u.id} className="text-sm py-1 border-b last:border-0 flex gap-2 items-center flex-wrap">
            <span className="flex-1">{u.name} · {u.email} · {u.role} · {u.status} · {u.analyses_count} analyses</span>
            {u.status === 'active' ? (
              <button onClick={() => setStatus(u.id, 'blocked')} className="text-red-600 underline">Block</button>
            ) : (
              <button onClick={() => setStatus(u.id, 'active')} className="text-green-600 underline">Unblock</button>
            )}
          </div>
        ))}
      </div>

      <div className="bg-white rounded shadow p-4">
        <h2 className="font-semibold mb-2">Recent activity</h2>
        {logs.map((l) => (
          <div key={l.id} className="text-sm py-1 border-b last:border-0">
            {l.action} · {l.user_email || l.user_id} · {l.timestamp && new Date(l.timestamp).toLocaleString()}
          </div>
        ))}
      </div>
    </div>
  )
}
