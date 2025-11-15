export default function Home() {
  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Upscale & Enhance with AI</h2>
      <p className="text-neutral-300 max-w-2xl">
        Upload an image and upscale it by 2× or 4× using Real‑ESRGAN. Perfect for restoring low‑res photos,
        improving product shots, or prepping visuals for print.
      </p>
      <div className="mt-6">
        <a href="/enhance" className="inline-block rounded-2xl bg-white/10 px-5 py-3 hover:bg-white/20 transition">
          Get Started →
        </a>
      </div>
    </div>
  )
}