import { useState } from 'react'
import { Link } from 'react-router-dom'
import api, { errMsg } from '../api'

export function verdictColor(v) {
  if (!v) return 'bg-slate-200 text-slate-700'
  if (v.startsWith('Likely human')) return 'bg-green-100 text-green-800'
  if (v.startsWith('Uncertain')) return 'bg-amber-100 text-amber-800'
  return 'bg-red-100 text-red-800'
}

function Score({ label, value, suffix = '' }) {
  return (
    <div className="bg-white rounded shadow p-3 text-center">
      <div className="text-2xl font-bold">
        {value ?? '—'}
        <span className="text-sm font-normal">{suffix}</span>
      </div>
      <div className="text-xs text-slate-500">{label}</div>
    </div>
  )
}

export default function AnalysisResult({ result, kind }) {
  const [trans, setTrans] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const m = result.metrics || {}
  const verdict = m.ai_verdict
  const confidence = m.ai_confidence

  const transform = async () => {
    setLoading(true)
    setError('')
    try {
      const { data } = await api.post(`/api/transform/${kind}`, {
        analysis_id: result.analysis_id,
      })
      setTrans(data)
    } catch (e) {
      setError(errMsg(e, 'Transformation failed'))
    } finally {
      setLoading(false)
    }
  }

  const deltas = trans?.comparison?.score_deltas || {}

  return (
    <div className="space-y-4 mt-4">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <Score label="Quality" value={result.quality_score} suffix="/100" />
        <Score label="AI Likelihood" value={result.ai_likelihood} suffix="%" />
        {result.readability_score != null && (
          <Score label="Readability" value={result.readability_score} suffix="/100" />
        )}
        <div className="bg-white rounded shadow p-3 text-center">
          <div className="text-xs mb-1">
            <span className={(result.ai_likelihood ?? 0) >= (100 - (result.ai_likelihood ?? 0)) ? "font-extrabold text-red-600" : "text-slate-600"}>AI {result.ai_likelihood ?? 0}%</span>
            {" | "}
            <span className={(100 - (result.ai_likelihood ?? 0)) > (result.ai_likelihood ?? 0) ? "font-extrabold text-green-600" : "text-slate-600"}>Human {100 - (result.ai_likelihood ?? 0)}%</span>
          </div>
          <span className={`inline-block px-2 py-1 rounded text-sm font-semibold ${verdictColor(verdict)}`}>
            {verdict || '—'}
          </span>
          <div className="text-xs text-slate-500 mt-1">
            {confidence ? `${confidence} confidence` : 'Verdict'}
          </div>
        </div>
      </div>

      {((m.ai_signals || []).length > 0 || (m.human_signals || []).length > 0) && (
        <div className="grid md:grid-cols-2 gap-3">
          {(m.ai_signals || []).length > 0 && (
            <div className="bg-red-50 rounded shadow p-4">
              <h3 className="font-semibold mb-2 text-sm text-red-800">Why it looks AI-written</h3>
              <ul className="list-disc ml-5 text-sm space-y-1 text-red-900">
                {m.ai_signals.map((s, k) => <li key={k}>{s}</li>)}
              </ul>
            </div>
          )}
          {(m.human_signals || []).length > 0 && (
            <div className="bg-green-50 rounded shadow p-4">
              <h3 className="font-semibold mb-2 text-sm text-green-800">Why it looks human-written</h3>
              <ul className="list-disc ml-5 text-sm space-y-1 text-green-900">
                {m.human_signals.map((s, k) => <li key={k}>{s}</li>)}
              </ul>
            </div>
          )}
        </div>
      )}

      <div className="grid md:grid-cols-2 gap-3">
        <div className="bg-white rounded shadow p-4">
          <h3 className="font-semibold mb-2">Issues</h3>
          <ul className="list-disc ml-5 text-sm space-y-1">
            {(result.issues || []).map((i, k) => <li key={k}>{i}</li>)}
          </ul>
        </div>
        <div className="bg-white rounded shadow p-4">
          <h3 className="font-semibold mb-2">Recommendations</h3>
          <ul className="list-disc ml-5 text-sm space-y-1">
            {(result.recommendations || []).map((r, k) => <li key={k}>{r}</li>)}
          </ul>
        </div>
      </div>

      {!trans && (
        <button
          onClick={transform}
          disabled={loading}
          className="px-4 py-2 rounded bg-indigo-600 text-white hover:bg-indigo-500 disabled:opacity-50"
        >
          {loading ? 'Transforming…' : kind === 'text' ? 'Rewrite with Knowledge Rewriter' : 'Transform & Explain Code'}
        </button>
      )}
      {error && <p className="text-red-600 text-sm">{error}</p>}

      {trans && (
        <div className="bg-white rounded shadow p-4 space-y-3">
          <h3 className="font-semibold">
            Transformed output <span className="text-xs font-normal text-slate-500">({trans.method})</span>
          </h3>
          <div className="flex gap-4 text-sm flex-wrap">
            {Object.entries(deltas).map(([k, d]) => (
              <span key={k}>
                {k}: {d.before} → <b>{d.after}</b> ({d.change > 0 ? '+' : ''}{d.change})
              </span>
            ))}
            {trans.comparison?.target_met != null && (
              <span>
                AI target (≤{trans.comparison.ai_likelihood_target}%):{' '}
                <b>{trans.comparison.target_met ? 'met ✓' : 'not met'}</b>
              </span>
            )}
          </div>
          <pre className="whitespace-pre-wrap text-sm bg-slate-50 p-3 rounded max-h-80 overflow-auto">
            {trans.transformed_content}
          </pre>
          {trans.explanation && <p className="text-sm"><b>Explanation:</b> {trans.explanation}</p>}
          {(trans.suggestions || []).length > 0 && (
            <ul className="list-disc ml-5 text-sm space-y-1">
              {trans.suggestions.map((s, k) => <li key={k}>{s}</li>)}
            </ul>
          )}
        </div>
      )}

      <div className="flex gap-3 text-sm">
        <Link to={`/verify?analysis=${result.analysis_id}`} className="text-indigo-600 underline">
          Verify my understanding →
        </Link>
        <Link to={`/report/${result.analysis_id}`} className="text-indigo-600 underline">
          Full report →
        </Link>
      </div>
    </div>
  )
}
