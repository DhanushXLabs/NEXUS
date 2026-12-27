import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import api, { errMsg } from '../api'

export default function Verify() {
  const [params] = useSearchParams()
  const [analysisId, setAnalysisId] = useState(params.get('analysis') || '')
  const [num, setNum] = useState(5)
  const [test, setTest] = useState(null)
  const [answers, setAnswers] = useState({})
  const [attempt, setAttempt] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const generate = async () => {
    setLoading(true)
    setError('')
    setAttempt(null)
    try {
      const { data } = await api.post('/api/verify/generate', {
        analysis_id: analysisId, num_questions: Number(num),
      })
      setTest(data)
      setAnswers({})
    } catch (e) {
      setError(errMsg(e, 'Could not generate test'))
    } finally {
      setLoading(false)
    }
  }

  const submit = async () => {
    setLoading(true)
    setError('')
    try {
      const { data } = await api.post('/api/verify/submit', {
        test_id: test.test_id,
        answers: Object.entries(answers).map(([question_id, answer]) => ({ question_id, answer })),
      })
      setAttempt(data)
    } catch (e) {
      setError(errMsg(e, 'Submit failed'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Knowledge Verification</h1>
      <div className="flex gap-2 flex-wrap">
        <input className="border rounded px-3 py-2 flex-1 min-w-64" placeholder="analysis_id"
          value={analysisId} onChange={(e) => setAnalysisId(e.target.value)} />
        <select className="border rounded px-3 py-2" value={num} onChange={(e) => setNum(e.target.value)}>
          {[3, 4, 5, 6, 8, 10].map((n) => <option key={n} value={n}>{n} questions</option>)}
        </select>
        <button onClick={generate} disabled={loading || !analysisId}
          className="px-4 py-2 rounded bg-indigo-600 text-white disabled:opacity-50">
          Generate test
        </button>
      </div>
      {error && <p className="text-red-600 text-sm">{error}</p>}

      {test && !attempt && (
        <div className="space-y-3">
          {test.questions.map((q, i) => (
            <div key={q.question_id} className="bg-white rounded shadow p-4">
              <p className="font-medium mb-2">{i + 1}. {q.question}</p>
              {q.type === 'short' && (
                <textarea className="w-full border rounded px-3 py-2 h-20"
                  value={answers[q.question_id] || ''}
                  onChange={(e) => setAnswers({ ...answers, [q.question_id]: e.target.value })} />
              )}
              {q.type === 'mcq' && (
                <div className="space-y-1">
                  {(q.options || []).map((o, k) => (
                    <label key={k} className="flex gap-2 text-sm">
                      <input type="radio" name={q.question_id} checked={answers[q.question_id] === String(k)}
                        onChange={() => setAnswers({ ...answers, [q.question_id]: String(k) })} />
                      {o}
                    </label>
                  ))}
                </div>
              )}
              {q.type === 'true_false' && (
                <div className="flex gap-4 text-sm">
                  {['true', 'false'].map((v) => (
                    <label key={v} className="flex gap-2">
                      <input type="radio" name={q.question_id} checked={answers[q.question_id] === v}
                        onChange={() => setAnswers({ ...answers, [q.question_id]: v })} />
                      {v}
                    </label>
                  ))}
                </div>
              )}
            </div>
          ))}
          <button onClick={submit} disabled={loading}
            className="px-4 py-2 rounded bg-green-600 text-white disabled:opacity-50">
            Submit answers
          </button>
        </div>
      )}

      {attempt && (
        <div className="bg-white rounded shadow p-4 space-y-3">
          <h2 className="text-xl font-bold">Understanding score: {attempt.score}/100</h2>
          <div className="text-sm">
            {Object.entries(attempt.topic_scores || {}).map(([t, s]) => (
              <div key={t}>{t}: {s}</div>
            ))}
          </div>
          {(attempt.results || []).map((r) => (
            <div key={r.question_id} className="border-t pt-2 text-sm">
              <p><b>{r.score >= 0.5 ? '✓' : '✗'}</b> {r.explanation}</p>
              <p className="text-slate-500">Your answer: {r.user_answer || '(blank)'}</p>
              {r.feedback && <p className="text-slate-600">{r.feedback}</p>}
            </div>
          ))}
          <ul className="list-disc ml-5 text-sm">
            {(attempt.recommendations || []).map((r, k) => <li key={k}>{r}</li>)}
          </ul>
        </div>
      )}
    </div>
  )
}
