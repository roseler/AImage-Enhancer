'use client'
import React, { useCallback, useState } from 'react'

export default function UploadDropzone({ onFile }: { onFile: (f: File) => void }) {
  const [hover, setHover] = useState(false)

  const onDrop = useCallback((e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    setHover(false)
    const f = e.dataTransfer.files?.[0]
    if (f) onFile(f)
  }, [onFile])

  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setHover(true) }}
      onDragLeave={() => setHover(false)}
      onDrop={onDrop}
      className={`border-2 border-dashed ${hover ? 'border-white/60 bg-white/5' : 'border-white/20'} rounded-2xl p-8 text-center`}
    >
      <p className="text-sm text-neutral-300">Drag & drop an image here, or</p>
      <label className="inline-block mt-3 cursor-pointer rounded-xl bg-white/10 px-4 py-2 hover:bg-white/20">
        Choose file
        <input type="file" accept="image/*" className="hidden" onChange={(e) => {
          const f = e.target.files?.[0]
          if (f) onFile(f)
        }} />
      </label>
    </div>
  )
}