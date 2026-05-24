import React from 'react'

export default function ScratchAlert({ scratches }) {
  return (
    <div className="card">
      <div className="text-xs text-track-muted uppercase tracking-wider mb-2">
        Scratches {scratches?.length > 0 && <span className="text-track-red ml-1">({scratches.length})</span>}
      </div>
      {scratches?.length > 0 ? (
        <ul className="space-y-1">
          {scratches.map(s => (
            <li key={s} className="flex items-center gap-2 text-sm text-track-red">
              <span className="text-base">❌</span> {s}
            </li>
          ))}
        </ul>
      ) : (
        <div className="flex items-center gap-2 text-track-green text-sm">
          <span className="text-base">✅</span> No scratches reported
        </div>
      )}
      <div className="mt-2 text-xs text-track-muted">
        Auto-fetched from Equibase · Refresh to update
      </div>
    </div>
  )
}
