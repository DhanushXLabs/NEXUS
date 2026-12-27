import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api, { errMsg } from '../api'

export default function History() {
  const [items, setItems] = useState([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [error, setError] = useState('')

  const load = async (p = 1) => {
    try {
      const { data } = await api.get(`/api/history?page=${p}&page_size=20`)
      setItems(data.items)
      setTotal(data.total)
      setPage(data.page)
    } catch (e) {
      setError(errMsg(e, 'Could not load history'))
    }
  }

  useEffect(() => { load(1) }, [])

  const remove = async (id) => {
    if (!window.confirm('Delete this analysis and all related records?')) return
    await api.delete(`/api/history/${id}`)
    load(page)
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">History ({total})</h1>
      {error && <p className="text-red-600 text-sm">{error}</p>}
      <div className="bg-white rounded shadow divide-y">
        {items.map((a) => (
          <div key={a.analysis_id} className="p-3 flex items-center gap-3 text-sm flex-wrap">
            <span className="px-2 py-0.5 rounded bg-slate-100">{a.input_type}</span>
            <Link to={`/report/${a.analysis_id}`} className="underline flex-1 truncate">
              {a.title || a.file_name || a.analysis_id.slice(0, 8)}
            </Link>
            <span>Q {a.quality_score} · AI {a.ai_likelihood}%</span>
            <Link to={`/verify?analysis=${a.analysis_id}`} className="text-indigo-600 underline">Verify</Link>
            <button onClick={() => remove(a.analysis_id)} className="text-red-600 underline">Delete</button>
          </div>
        ))}
        {items.length === 0 && <p className="p-3 text-sm text-slate-500">Nothing here yet.</p>}
      </div>
      <div className="flex gap-2">
        <button disabled={page <= 1} onClick={() => load(page - 1)}
          className="px-3 py-1 border rounded disabled:opacity-50">Prev</button>
        <span className="text-sm py-1">Page {page}</span>
        <button disabled={items.length < 20} onClick={() => load(page + 1)}
          className="px-3 py-1 border rounded disabled:opacity-50">Next</button>
      </div>
    </div>
  )
}
