import '../styles/globals.css'
import React from 'react'

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="min-h-screen flex flex-col">
          <header className="border-b border-neutral-800 p-4">
            <div className="max-w-5xl mx-auto flex items-center justify-between">
              <h1 className="text-xl font-semibold">AI Image Enhancer</h1>
              <a href="/enhance" className="text-sm underline">Enhance</a>
            </div>
          </header>
          <main className="flex-1 max-w-5xl mx-auto w-full p-6">{children}</main>
          <footer className="border-t border-neutral-800 p-4 text-center text-xs text-neutral-400">
            © {new Date().getFullYear()} AI Image Enhancer
          </footer>
        </div>
      </body>
    </html>
  )
}