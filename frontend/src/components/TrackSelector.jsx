import React from 'react'

export default function TrackSelector({ tracks, value, onChange }) {
  return (
    <div className="flex flex-col gap-2">
      <label className="text-xs text-track-muted uppercase tracking-wider">
        Race Track
      </label>
      <select
        value={value}
        onChange={e => onChange(e.target.value)}
        className="bg-track-card border border-track-border rounded-lg px-3 py-2 text-sm
                   text-gray-200 focus:outline-none focus:border-track-gold
                   hover:border-track-gold/50 transition-colors"
      >
        <option value="">Auto-detect from DRF file</option>
        {tracks.map(t => (
          <option key={t.code} value={t.code}>
            {t.name}
          </option>
        ))}
      </select>
    </div>
  )
}
