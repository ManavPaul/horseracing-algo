import React, { useState, useEffect } from 'react'

export default function Header() {
  const [time, setTime] = useState(new Date())

  useEffect(() => {
    const t = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(t)
  }, [])

  return (
    <header className="border-b border-track-border bg-track-card sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="text-2xl">🏇</span>
          <div>
            <div className="text-track-gold font-bold text-lg leading-tight">RACING ALGORITHM</div>
            <div className="text-track-muted text-xs">DRF-Powered Prediction Engine v2.1</div>
          </div>
        </div>
        <div className="text-right">
          <div className="text-track-gold font-mono text-lg font-bold">
            {time.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
          </div>
          <div className="text-track-muted text-xs">
            {time.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric' })}
          </div>
        </div>
      </div>
    </header>
  )
}
