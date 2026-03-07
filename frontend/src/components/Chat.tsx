import React, { useState, useRef, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export interface Citation {
  document_id: number
  chunk_id: number
  score: number
  snippet: string
  page_range?: string | null
}

export function Chat({
  documentId,
  documentStatus,
  onStatusChange,
}: {
  documentId: number
  documentStatus?: string
  onStatusChange?: () => void
}) {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState<Array<{ role: 'user' | 'assistant'; content: string; citations?: Citation[] }>>([])
  const [busy, setBusy] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    setMessages([])
  }, [documentId])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const ask = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!documentId || !question.trim()) return
    const q = question.trim()
    setQuestion('')
    setMessages((prev) => [...prev, { role: 'user', content: q }])
    setBusy(true)
    try {
      const r = await fetch(`${API_BASE}/api/v1/qa/ask_direct/${documentId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: q }),
      })
      if (!r.ok) {
        let msg = `${r.status} ${r.statusText}`
        try {
          const j = await r.json()
          msg = j.detail || JSON.stringify(j)
        } catch {}
        throw new Error(msg)
      }
      const data = await r.json()
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: data.answer, citations: data.citations || [] },
      ])
      onStatusChange?.()
    } catch (e) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `Error: ${(e as Error).message}`, citations: [] },
      ])
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="flex flex-col flex-1 min-h-0">
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-center py-12 text-[var(--text-muted)] text-sm">
            {documentStatus === 'done'
              ? 'Ask anything about this document. Answers use the indexed content (works for large docs).'
              : documentStatus === 'indexing'
                ? 'Document is still indexing. You can ask now; answers may use direct mode until indexing finishes.'
                : 'Select a document and ask a question.'}
          </div>
        )}
        {messages.map((m, i) => (
          <div
            key={i}
            className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[85%] rounded-2xl px-4 py-3 ${
                m.role === 'user'
                  ? 'bg-[var(--accent)]/20 text-[var(--text)] border border-[var(--accent)]/30'
                  : 'bg-[var(--bg-card)] border border-[var(--border)]'
              }`}
            >
              {m.role === 'user' ? (
                <p className="text-sm whitespace-pre-wrap">{m.content}</p>
              ) : (
                <>
                  <div className="prose prose-invert prose-sm max-w-none text-[var(--text)]">
                    <ReactMarkdown>{m.content}</ReactMarkdown>
                  </div>
                  {m.citations && m.citations.length > 0 && (
                    <div className="mt-3 pt-3 border-t border-[var(--border)]">
                      <p className="text-xs font-medium text-[var(--text-muted)] mb-2">Sources</p>
                      <ul className="space-y-1.5">
                        {m.citations.map((c, j) => (
                          <li key={j} className="text-xs text-[var(--text-muted)] flex gap-2">
                            {c.page_range && (
                              <span className="font-medium text-[var(--accent)]">p.{c.page_range}</span>
                            )}
                            <span className="line-clamp-2">{c.snippet}</span>
                            <span className="text-[var(--text-muted)]/80">({(c.score * 100).toFixed(0)}%)</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </>
              )}
            </div>
          </div>
        ))}
        {busy && (
          <div className="flex justify-start">
            <div className="rounded-2xl px-4 py-3 bg-[var(--bg-card)] border border-[var(--border)]">
              <span className="text-sm text-[var(--text-muted)]">Thinking…</span>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <form onSubmit={ask} className="p-4 border-t border-[var(--border)] bg-[var(--bg-card)]/30">
        <div className="flex gap-2">
          <input
            type="text"
            placeholder="Ask a question about this document…"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            disabled={busy}
            className="flex-1 rounded-xl border border-[var(--border)] bg-[var(--bg-app)] px-4 py-3 text-sm text-[var(--text)] placeholder:text-[var(--text-muted)] focus:outline-none focus:ring-2 focus:ring-[var(--accent)]/50"
          />
          <button
            type="submit"
            disabled={busy || !question.trim()}
            className="rounded-xl bg-[var(--accent)] px-5 py-3 text-sm font-medium text-white hover:opacity-90 disabled:opacity-50 disabled:cursor-not-allowed transition-opacity"
          >
            Ask
          </button>
        </div>
      </form>
    </div>
  )
}
