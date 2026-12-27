import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import api, { errMsg } from '../api'
import { verdictColor } from '../components/AnalysisResult'

export default function Report() {
  const { id } = useParams()
  const [rep, setRep] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get(`/api/history/${id}/report`)
      .then(({ data }) => setRep(data))
      .catch((e) => setError(errMsg(e, 'Could not load report')))
  }, [id])

  if (error) return <p className="text-red-600">{error}</p>
  if (!rep) return <p>Loading…</p>

  const { summary, detail } = rep
  const m = detail.result.metrics || {}

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Analysis Report</h1>
      <div className="bg-white rounded shadow p-4 grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
        <div><b>Type:</b> {summary.input_type}</div>
        <div><b>Quality:</b> {summary.quality_score}/100</div>
        <div><b>AI:</b> {summary.ai_likelihood}%</div>
        <div><b>Best understanding:</b> {summary.best_understanding_score ?? '—'}</div>
      </div>

      <div className="bg-white rounded shadow p-4">
        <h2 className="font-semibold mb-2">Original analysis</h2>
        <p>
          <span className={`px-2 py-1 rounded text-sm font-semibold ${verdictColor(m.ai_verdict)}`}>
            {m.ai_verdict} ({detail.result.ai_likelihood}%)
          </span>
        </p>
        <h3 className="font-medium mt-3">Issues</h3>
        <ul className="list-disc ml-5 text-sm">{(detail.result?.issues || []).map((i, k) => <li key={k}>{i}</li>)}</ul>
      </div>

      {detail.transformation && (
        <div className="bg-white rounded shadow p-4">
          <h2 className="font-semibold mb-2">Transformation ({detail.transformation.method})</h2>
          <pre className="whitespace-pre-wrap text-sm bg-slate-50 p-3 rounded max-h-72 overflow-auto">
            {detail.transformation.transformed_content}
          </pre>
          <p className="text-sm mt-2">
            AI change: {(detail.transformation.comparison?.score_deltas?.ai_likelihood?.change) ?? '—'}
          </p>
        </div>
      )}

      <div className="bg-white rounded shadow p-4">
        <h2 className="font-semibold mb-2">Verification ({(detail.verification || []).length} tests)</h2>
        {(detail.verification || []).map((t) => (
          <div key={t.test_id} className="text-sm border-b last:border-0 py-1">
            {t.num_questions} questions · {(t.attempts || []).length} attempt(s) · best:{' '}
            {(t.attempts || []).length ? Math.max(...t.attempts.map((a) => a.score || 0)) : '—'}
          </div>
        ))}
        {(detail.verification || []).length === 0 && <p className="text-sm text-slate-500">No verification yet.</p>}
      </div>
    </div>
  )
}
