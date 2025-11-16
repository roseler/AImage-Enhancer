'use client'
import React, { useState } from 'react'
import UploadDropzone from '@/components/UploadDropzone'
import OptionsForm from '@/components/OptionsForm'
import BeforeAfter from '@/components/BeforeAfter'
import { enhanceImage } from '@/lib/api'

export default function EnhancePage() {
  const [file, setFile] = useState<File | null>(null)
  const [scale, setScale] = useState(4)
  const [busy, setBusy] = useState(false)
  const [result, setResult] = useState<{ input_url: string; output_url: string } | null>(null)
  const [error, setError] = useState<string | null>(null)

  const run = async () => {
    if (!file) return
    setBusy(true); setError(null); setResult(null)
    try {
      const r = await enhanceImage(file, scale)
      const base = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'
      setResult({ input_url: base + r.input_url, output_url: base + r.output_url })
    } catch (e: any) {
      setError(e.message || 'Enhancement failed')
    } finally { setBusy(false) }
  }

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Enhance your image</h2>
      <UploadDropzone onFile={setFile} />
      <OptionsForm scale={scale} setScale={setScale} onSubmit={run} disabled={!file || busy} />
      {busy && <p className="text-sm text-neutral-400">Processing… this may take a moment.</p>}
      {error && <p className="text-sm text-red-400">{error}</p>}
      {result && <BeforeAfter beforeUrl={result.input_url} afterUrl={result.output_url} />}
    </div>
  )
}