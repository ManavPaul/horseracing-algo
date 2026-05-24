const BASE = import.meta.env.VITE_API_URL || ''

export async function fetchTracks() {
  const r = await fetch(`${BASE}/api/tracks`)
  if (!r.ok) throw new Error('Failed to fetch tracks')
  return r.json()
}

export async function analyzeRaceCard({ file, trackCode, manualWet }) {
  const form = new FormData()
  form.append('file', file)
  if (trackCode) form.append('track_code', trackCode)
  if (manualWet !== undefined) form.append('manual_wet', manualWet)

  const r = await fetch(`${BASE}/api/analyze`, { method: 'POST', body: form })
  if (!r.ok) {
    const err = await r.json().catch(() => ({ detail: 'Server error' }))
    throw new Error(err.detail || 'Analysis failed')
  }
  return r.json()
}

export async function fetchWeather(lat, lon) {
  const r = await fetch(`${BASE}/api/weather?lat=${lat}&lon=${lon}`)
  if (!r.ok) return null
  return r.json()
}
