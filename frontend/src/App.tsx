import React, { useEffect, useState } from 'react'
import { Upload } from './components/Upload'
import { Chat } from './components/Chat'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export default function App() {
  const [documents, setDocuments] = useState<any[]>([])
  const [loading, setLoading] = useState(false)
  const [selectedDocId, setSelectedDocId] = useState<number | null>(null)
  const uniqueDocs = React.useMemo(() => {
    const byName = new Map<string, any>()
    for (const d of documents) {
      // Keep the latest entry for a filename
      byName.set(d.filename, d)
    }
    return Array.from(byName.values())
  }, [documents])

  const reloadDocs = async () => {
    setLoading(true)
    try {
      const r = await fetch(`${API_BASE}/api/v1/documents/`)
      const data = await r.json()
      setDocuments(data)
      const list = data
      if (list.length && !selectedDocId) setSelectedDocId(list[list.length - 1].id)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { reloadDocs() }, [])

  // Direct-ask mode (no indexing UI)

  return (
    <div style={{ maxWidth: 900, margin: '0 auto', padding: 24, fontFamily: 'system-ui, sans-serif' }}>
      <h1>Document Q&A</h1>
      <p>Upload a document, then ask questions directly (no indexing).</p>
      <Upload onUploaded={reloadDocs} />

      {loading ? <p>Loading documents…</p> : (
        uniqueDocs.length > 0 ? (
          <div style={{ display: 'flex', gap: 8, alignItems: 'center', margin: '8px 0 16px' }}>
            <label>
              Ask about:
              <select value={selectedDocId ?? ''} onChange={(e) => setSelectedDocId(Number(e.target.value) || null)} style={{ marginLeft: 8 }}>
                {uniqueDocs.map((d) => (<option key={d.id} value={d.id}>{d.filename}</option>))}
              </select>
            </label>
          </div>
        ) : (
          <p style={{ margin: '8px 0 16px' }}>No documents yet. Upload one to ask questions.</p>
        )
      )}

      <h2>Chat</h2>
      <Chat documentId={selectedDocId ?? undefined} />
    </div>
  )
}
