import React, { useEffect, useState, useCallback } from 'react'
import { Upload } from './components/Upload'
import { Chat } from './components/Chat'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export interface Doc {
  id: number
  filename: string
  content_type: string
  created_at: string
  index_status?: string
  page_count?: number | null
  index_error?: string | null
}

export default function App() {
  const [documents, setDocuments] = useState<Doc[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedDocId, setSelectedDocId] = useState<number | null>(null)

  const reloadDocs = useCallback(async () => {
    setLoading(true)
    try {
      const r = await fetch(`${API_BASE}/api/v1/documents/`)
      if (!r.ok) throw new Error('Failed to load documents')
      const data = await r.json()
      setDocuments(data)
      if (data.length && !selectedDocId) setSelectedDocId(data[0].id)
    } finally {
      setLoading(false)
    }
  }, [selectedDocId])

  useEffect(() => {
    reloadDocs()
  }, [])

  const hasIndexing = documents.some((d) => d.index_status === 'indexing')
  useEffect(() => {
    if (!hasIndexing) return
    const t = setInterval(reloadDocs, 2500)
    return () => clearInterval(t)
  }, [hasIndexing, reloadDocs])

  const selectedDoc = documents.find((d) => d.id === selectedDocId)

  return (
    <div className="flex h-screen overflow-hidden bg-[var(--bg-app)]">
      {/* Sidebar */}
      <aside className="w-72 flex-shrink-0 flex flex-col border-r border-[var(--border)] bg-[var(--bg-sidebar)]">
        <div className="p-4 border-b border-[var(--border)]">
          <h1 className="text-lg font-semibold text-white tracking-tight">Document Reader</h1>
          <p className="text-xs text-[var(--text-muted)] mt-0.5">Upload & ask — scales to 100k+ pages</p>
        </div>
        <Upload onUploaded={reloadDocs} />
        <div className="flex-1 overflow-y-auto p-2">
          {loading ? (
            <p className="text-sm text-[var(--text-muted)] px-2">Loading…</p>
          ) : documents.length === 0 ? (
            <p className="text-sm text-[var(--text-muted)] px-2">No documents. Upload one to start.</p>
          ) : (
            <ul className="space-y-1">
              {documents.map((d) => (
                <li key={d.id}>
                  <button
                    type="button"
                    onClick={() => setSelectedDocId(d.id)}
                    className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors ${
                      selectedDocId === d.id
                        ? 'bg-[var(--accent-dim)]/20 text-[var(--accent)] border border-[var(--accent)]/40'
                        : 'text-[var(--text)] hover:bg-[var(--bg-card)] border border-transparent'
                    }`}
                  >
                    <span className="block truncate font-medium">{d.filename}</span>
                    <span className="flex items-center gap-1.5 mt-1">
                      <StatusBadge status={d.index_status} />
                      {d.page_count != null && (
                        <span className="text-[var(--text-muted)] text-xs">{d.page_count} pages</span>
                      )}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </aside>

      {/* Main: chat */}
      <main className="flex-1 flex flex-col min-w-0">
        {selectedDoc ? (
          <>
            <div className="px-4 py-2 border-b border-[var(--border)] bg-[var(--bg-card)]/50">
              <p className="text-sm text-[var(--text-muted)]">
                Asking about: <span className="text-[var(--text)] font-medium">{selectedDoc.filename}</span>
              </p>
            </div>
            <Chat documentId={selectedDoc.id} documentStatus={selectedDoc.index_status} onStatusChange={reloadDocs} />
          </>
        ) : (
          <div className="flex-1 flex items-center justify-center text-[var(--text-muted)]">
            Select or upload a document to start asking questions.
          </div>
        )}
      </main>
    </div>
  )
}

function StatusBadge({ status }: { status?: string }) {
  const s = status || 'pending'
  const styles: Record<string, string> = {
    done: 'bg-[var(--success)]/20 text-[var(--success)]',
    indexing: 'bg-[var(--warning)]/20 text-[var(--warning)]',
    pending: 'bg-[var(--text-muted)]/20 text-[var(--text-muted)]',
    failed: 'bg-[var(--error)]/20 text-[var(--error)]',
  }
  const labels: Record<string, string> = {
    done: 'Ready',
    indexing: 'Indexing…',
    pending: 'Pending',
    failed: 'Failed',
  }
  return (
    <span className={`inline-block px-1.5 py-0.5 rounded text-xs font-medium ${styles[s] || styles.pending}`}>
      {labels[s] || s}
    </span>
  )
}
