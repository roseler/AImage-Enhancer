'use client'
import React from 'react'

export default function OptionsForm({ scale, setScale, onSubmit, disabled }: {
  scale: number; setScale: (n: number) => void; onSubmit: () => void; disabled?: boolean
}) {
  return (
    <div className="flex items-center gap-4">
      <label className="text-sm">Scale</label>
      <select value={scale} onChange={(e) => setScale(parseInt(e.target.value))} className="bg-neutral-900 border border-white/10 rounded-xl px-3 py-2">
        <option value={2}>2×</option>
        <option value={4}>4×</option>
      </select>
      <button onClick={onSubmit} disabled={disabled} className="rounded-xl bg-white/10 px-4 py-2 disabled:opacity-50 hover:bg-white/20">
        Enhance
      </button>
    </div>
  )
}