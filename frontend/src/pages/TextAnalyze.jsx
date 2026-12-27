import { useState } from 'react'
import api, { errMsg } from '../api'
import AnalysisResult from '../components/AnalysisResult'

export default function TextAnalyze() {
  const [content, setContent] = useState('')
  const [title, setTitle] = useState('')
  const [file, setFile] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const run = async () => {
    setLoading(true)
    setError('')
    setResult(null)
    try {
      let data
      if (file) {
        const form = new FormData()
        form.append('file', file)
        if (title) form.append('title', title)
        ;({ data } = await api.post('/api/analyze/upload', form))
      } else {
        ;({ data } = await api.post('/api/analyze/text', { content, title: title || null }))
      }
      setResult(data)
    } catch (e) {
      setError(!e.response
        ? 'Cannot reach the server (it may be restarting). Wait a few seconds and retry.'
        : errMsg(e, 'Analysis failed'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Text Analysis</h1>
      <input className="w-full border rounded px-3 py-2" placeholder="Title (optional)"
        value={title} onChange={(e) => setTitle(e.target.value)} />
      <textarea className="w-full border rounded px-3 py-2 h-48"
        placeholder="Paste your text here…"
        value={content} onChange={(e) => setContent(e.target.value)} />
      <div className="flex items-center gap-3 flex-wrap">
        <input type="file" accept=".txt,.md,.pdf,.docx" onChange={(e) => setFile(e.target.files[0])} />
        <button onClick={run} disabled={loading || (!content.trim() && !file)}
          className="px-4 py-2 rounded bg-indigo-600 text-white hover:bg-indigo-500 disabled:opacity-50">
          {loading ? 'Analyzing…' : 'Analyze'}
        </button>
      </div>
      {error && <p className="text-red-600 text-sm">{error}</p>}
      {result && <AnalysisResult result={result} kind="text" />}
    </div>
  )
}
