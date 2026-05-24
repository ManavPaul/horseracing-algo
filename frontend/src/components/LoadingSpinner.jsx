import React from 'react'

export default function LoadingSpinner() {
  return (
    <div className="flex flex-col items-center justify-center py-16 gap-4">
      <div className="text-5xl animate-bounce">🏇</div>
      <div className="text-track-gold font-bold text-lg tracking-widest">ANALYZING RACE CARD…</div>
      <div className="text-track-muted text-sm text-center max-w-sm">
        Parsing DRF · Fetching weather · Checking scratches · Running algorithm
      </div>
      <div className="flex gap-1 mt-2">
        {[0,1,2,3,4].map(i => (
          <div
            key={i}
            className="w-2 h-2 rounded-full bg-track-gold animate-pulse"
            style={{ animationDelay: `${i * 150}ms` }}
          />
        ))}
      </div>
    </div>
  )
}
