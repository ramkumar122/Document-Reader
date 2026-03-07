import React, { useState, useRef } from 'react'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export function Upload({ onUploaded }: { onUploaded: () => void }) {
  const [file, setFile] = useState<File | null>(null)
  const [busy, setBusy] = useState(false)
  const [progress, setProgress] = useState<'idle' | 'uploading' | 'done'>('idle')
  const [drag, setDrag] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!file) return
    setBusy(true)
    setProgress('uploading')
    try {
      const form = new FormData()
      form.append('file', file)
      const r = await fetch(`${API_BASE}/api/v1/documents/upload`, {
        method: 'POST',
        body: form,
      })
      if (!r.ok) {
        const err = await r.json().catch(() => ({}))
        throw new Error(err.detail || 'Upload failed')
      }
      setProgress('done')
      setFile(null)
      if (inputRef.current) inputRef.current.value = ''
      onUploaded()
    } catch (e) {
      alert((e as Error).message)
    } finally {
      setBusy(false)
      setProgress('idle')
    }
  }

  const accept = '.txt,.pdf,.doc,.docx,.xlsx,.xls'
  const onDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setDrag(false)
    const f = e.dataTransfer.files?.[0]
    if (f) setFile(f)
  }
  const onDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setDrag(true)
  }
  const onDragLeave = () => setDrag(false)

  return (
    <div className="p-3 border-b border-[var(--border)]">
      <form onSubmit={submit} className="space-y-2">
        <div
          onDrop={onDrop}
          onDragOver={onDragOver}
          onDragLeave={onDragLeave}
          className={`border-2 border-dashed rounded-xl p-4 text-center transition-colors ${
            drag ? 'border-[var(--accent)] bg-[var(--accent)]/10' : 'border-[var(--border)] bg-[var(--bg-card)]/50'
          }`}
        >
          <input
            ref={inputRef}
            type="file"
            accept={accept}
            className="hidden"
            id="file-upload"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
          />
          <label htmlFor="file-upload" className="cursor-pointer block">
            {file ? (
              <p className="text-sm text-[var(--text)] font-medium truncate">{file.name}</p>
            ) : (
              <p className="text-sm text-[var(--text-muted)]">Drop a file or click to upload</p>
            )}
            <p className="text-xs text-[var(--text-muted)] mt-1">PDF, Word, Excel, TXT</p>
          </label>
        </div>
        <button
          type="submit"
          disabled={!file || busy}
          className="w-full py-2 rounded-lg bg-[var(--accent)] text-white font-medium text-sm hover:opacity-90 disabled:opacity-50 disabled:cursor-not-allowed transition-opacity"
        >
          {busy ? (progress === 'uploading' ? 'Uploading…' : 'Processing…') : 'Upload'}
        </button>
      </form>
    </div>
  )
}
