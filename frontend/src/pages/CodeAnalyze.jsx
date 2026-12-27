import { useState } from 'react'
import api, { errMsg } from '../api'
import AnalysisResult from '../components/AnalysisResult'

const LANGS = ['python', 'java', 'c', 'cpp', 'javascript', 'html', 'css', 'sql']

export default function CodeAnalyze() {
  const [code, setCode] = useState('')
  const [language, setLanguage] = useState('python')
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
        form.append('language', language)
        if (title) form.append('title', title)
        ;({ data } = await api.post('/api/analyze/upload', form))
      } else {
        ;({ data } = await api.post('/api/analyze/code', { code, language, title: title || null }))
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
      <h1 className="text-2xl font-bold">Code Analysis</h1>
      <div className="flex gap-3 flex-wrap">
        <input className="border rounded px-3 py-2 flex-1" placeholder="Title (optional)"
          value={title} onChange={(e) => setTitle(e.target.value)} />
        <select className="border rounded px-3 py-2" value={language}
          onChange={(e) => setLanguage(e.target.value)}>
          {LANGS.map((l) => <option key={l} value={l}>{l}</option>)}
        </select>
      </div>
      <textarea className="w-full border rounded px-3 py-2 h-64 font-mono text-sm"
        placeholder="Paste your source code here…"
        value={code} onChange={(e) => setCode(e.target.value)} />
      <div className="flex items-center gap-3 flex-wrap">
        <input type="file" onChange={(e) => setFile(e.target.files[0])} />
        <button onClick={run} disabled={loading || (!code.trim() && !file)}
          className="px-4 py-2 rounded bg-indigo-600 text-white hover:bg-indigo-500 disabled:opacity-50">
          {loading ? 'Analyzing…' : 'Analyze'}
        </button>
      </div>
      {error && <p className="text-red-600 text-sm">{error}</p>}
      {result && <AnalysisResult result={result} kind="code" />}
    </div>
  )
}
