import React, { useState } from 'react'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export function Chat({ documentId }: { documentId?: number }) {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState<string | null>(null)
  const [citations, setCitations] = useState<any[]>([])
  const [busy, setBusy] = useState(false)

  // Direct ask only (File API)

  const askDirect = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!documentId) {
      alert('Select a document to ask directly against')
      return
    }
    setBusy(true)
    setAnswer(null)
    setCitations([])
    try {
      const r = await fetch(`${API_BASE}/api/v1/qa/ask_direct/${documentId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question }),
      })
      if (!r.ok) {
        let msg = `${r.status} ${r.statusText}`
        try { const j = await r.json(); msg = j.detail || JSON.stringify(j) } catch {}
        throw new Error(msg)
      }
      const data = await r.json()
      setAnswer(data.answer)
      setCitations(data.citations || [])
    } catch (e) {
      alert((e as Error).message || 'Failed to fetch')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div>
      <form onSubmit={askDirect} style={{ display: 'flex', gap: 8, alignItems: 'center', marginBottom: 16 }}>
        <input
          style={{ flex: 1, padding: 8 }}
          placeholder="Ask a question about the selected document (direct via Gemini)"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button disabled={!question || busy} title="Send the file directly to Gemini without indexing">{busy ? 'Asking...' : 'Ask'}</button>
      </form>
      {answer && (
        <div>
          <h3>Answer</h3>
          <pre style={{ whiteSpace: 'pre-wrap' }}>{answer}</pre>
          {!!citations.length && (
            <div>
              <h4>Citations</h4>
              <ul>
                {citations.map((c, i) => (
                  <li key={i}>Doc {c.document_id}, Chunk {c.chunk_id}, score {c.score.toFixed(3)} — {c.snippet}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  )}
