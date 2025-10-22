import React, { useState } from 'react'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export function Upload({ onUploaded }: { onUploaded: () => void }) {
  const [file, setFile] = useState<File | null>(null)
  const [busy, setBusy] = useState(false)

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!file) return
    setBusy(true)
    try {
      const form = new FormData()
      form.append('file', file)
      const r = await fetch(`${API_BASE}/api/v1/documents/upload`, {
        method: 'POST',
        body: form,
      })
      if (!r.ok) throw new Error('Upload failed')
      onUploaded()
    } catch (e) {
      alert((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form onSubmit={submit} style={{ display: 'flex', gap: 8, alignItems: 'center', marginBottom: 16 }}>
      <input type="file" onChange={(e) => setFile(e.target.files?.[0] || null)} />
      <button type="submit" disabled={!file || busy}>{busy ? 'Uploading...' : 'Upload'}</button>
    </form>
  )
}
