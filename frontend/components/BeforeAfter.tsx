'use client'
import Image from 'next/image'

export default function BeforeAfter({ beforeUrl, afterUrl }: { beforeUrl: string, afterUrl: string }) {
  return (
    <div className="grid md:grid-cols-2 gap-6 items-start">
      <div>
        <h3 className="mb-2 text-sm text-neutral-400">Original</h3>
        <div className="relative aspect-video w-full overflow-hidden rounded-xl border border-white/10">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={beforeUrl} alt="Original" className="object-contain w-full h-full bg-black" />
        </div>
      </div>
      <div>
        <h3 className="mb-2 text-sm text-neutral-400">Enhanced</h3>
        <div className="relative aspect-video w-full overflow-hidden rounded-xl border border-white/10">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={afterUrl} alt="Enhanced" className="object-contain w-full h-full bg-black" />
        </div>
      </div>
    </div>
  )
}