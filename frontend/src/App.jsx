import React, { useState, useEffect, useCallback } from 'react'
import { fetchTracks, analyzeRaceCard } from './api/client'
import Header from './components/Header'
import TrackSelector from './components/TrackSelector'
import FileUpload from './components/FileUpload'
import WeatherWidget from './components/WeatherWidget'
import ScratchAlert from './components/ScratchAlert'
import RaceCard from './components/RaceCard'
import QuickCard from './components/QuickCard'
import LoadingSpinner from './components/LoadingSpinner'

export default function App() {
  const [tracks, setTracks]         = useState([])
  const [trackCode, setTrackCode]   = useState('')
  const [file, setFile]             = useState(null)
  const [manualWet, setManualWet]   = useState(null)   // null = auto
  const [loading, setLoading]       = useState(false)
  const [error, setError]           = useState(null)
  const [result, setResult]         = useState(null)
  const [activeRace, setActiveRace] = useState(null)

  useEffect(() => {
    fetchTracks().then(setTracks).catch(() => {})
  }, [])

  const handleAnalyze = useCallback(async () => {
    if (!file) return
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const data = await analyzeRaceCard({ file, trackCode: trackCode || undefined, manualWet })
      setResult(data)
      setActiveRace(data.races?.[0]?.race_num ?? null)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [file, trackCode, manualWet])

  const activeRaceData = result?.races?.find(r => r.race_num === activeRace)

  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1 max-w-7xl mx-auto w-full px-4 py-6 space-y-6">

        {/* ── Top controls ── */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <TrackSelector
            tracks={tracks}
            value={trackCode}
            onChange={setTrackCode}
          />
          <div className="flex flex-col gap-2">
            <label className="text-xs text-track-muted uppercase tracking-wider">Track Condition Override</label>
            <div className="flex gap-2">
              {[['auto', null], ['fast/firm', false], ['wet/sloppy', true]].map(([label, val]) => (
                <button
                  key={label}
                  onClick={() => setManualWet(val)}
                  className={`flex-1 text-xs py-2 rounded-lg border transition-all ${
                    manualWet === val
                      ? 'border-track-gold text-track-gold bg-track-gold/10'
                      : 'border-track-border text-track-muted hover:border-track-gold/50'
                  }`}
                >
                  {label.toUpperCase()}
                </button>
              ))}
            </div>
          </div>
          <div className="flex items-end">
            <button
              onClick={handleAnalyze}
              disabled={!file || loading}
              className="btn-primary w-full h-10 text-sm disabled:opacity-40 disabled:cursor-not-allowed"
            >
              {loading ? 'ANALYZING…' : '🏇 RUN ALGORITHM'}
            </button>
          </div>
        </div>

        {/* ── File upload ── */}
        <FileUpload file={file} onFile={setFile} />

        {/* ── Error ── */}
        {error && (
          <div className="card border-track-red/50 text-track-red text-sm">
            ⚠ {error}
          </div>
        )}

        {/* ── Loading ── */}
        {loading && <LoadingSpinner />}

        {/* ── Results ── */}
        {result && !loading && (
          <>
            {/* Meta row */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <WeatherWidget weather={result.weather} isWet={result.is_wet_track} condition={result.track_condition} />
              <ScratchAlert scratches={result.scratches} />
              <div className="card flex flex-col justify-between">
                <div className="text-xs text-track-muted uppercase tracking-wider mb-1">Card Info</div>
                <div className="text-2xl font-bold text-track-gold">{result.track}</div>
                <div className="text-sm text-gray-300">{result.date}</div>
                <div className="text-sm text-track-muted mt-1">{result.races.length} races parsed</div>
                <div className={`mt-2 text-xs font-bold ${result.is_wet_track ? 'text-track-blue' : 'text-track-green'}`}>
                  {result.is_wet_track ? '💧 WET TRACK — slop/soft weights active' : '☀ FAST TRACK — dry weights active'}
                </div>
              </div>
            </div>

            {/* Quick card summary */}
            <QuickCard races={result.races} onSelectRace={setActiveRace} activeRace={activeRace} />

            {/* Race selector tabs */}
            <div className="flex gap-1.5 flex-wrap">
              {result.races.map(r => (
                <button
                  key={r.race_num}
                  onClick={() => setActiveRace(r.race_num)}
                  className={`px-3 py-1.5 rounded-lg text-sm font-bold border transition-all ${
                    activeRace === r.race_num
                      ? 'bg-track-gold text-black border-track-gold'
                      : 'border-track-border text-track-muted hover:border-track-gold/60'
                  }`}
                >
                  R{r.race_num}
                  <span className={`ml-1.5 text-xs ${
                    r.confidence === 'HIGH' ? 'text-track-green' :
                    r.confidence === 'MEDIUM' ? 'text-track-orange' : 'text-track-red'
                  }`}>
                    {r.confidence === 'HIGH' ? '⭐⭐⭐' : r.confidence === 'MEDIUM' ? '⭐⭐' : '⭐'}
                  </span>
                </button>
              ))}
            </div>

            {/* Active race detail */}
            {activeRaceData && (
              <RaceCard race={activeRaceData} isWet={result.is_wet_track} />
            )}
          </>
        )}
      </main>

      <footer className="border-t border-track-border text-center text-xs text-track-muted py-4 mt-8">
        Horse Racing Algorithm v2.1 · Calibrated on MTH 05/24/2026 · For informational use only
      </footer>
    </div>
  )
}
