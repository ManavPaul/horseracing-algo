import React from 'react'

const ICONS = {
  FAST: '☀️', GOOD: '⛅', SLOPPY: '🌧️', MUDDY: '⛈️',
  FIRM: '☀️', SOFT: '🌦️', YIELDING: '🌧️', HEAVY: '⛈️',
}

export default function WeatherWidget({ weather, isWet, condition }) {
  if (!weather) return (
    <div className="card flex items-center gap-3">
      <span className="text-3xl">🌡️</span>
      <div>
        <div className="text-xs text-track-muted uppercase tracking-wider">Weather</div>
        <div className="text-sm text-track-muted mt-1">Set OPENWEATHER_API_KEY to enable live weather</div>
      </div>
    </div>
  )

  const icon = ICONS[weather.track_condition_estimate] || (weather.is_raining ? '🌧️' : '☀️')

  return (
    <div className={`card ${isWet ? 'border-track-blue/60' : 'border-track-green/30'}`}>
      <div className="text-xs text-track-muted uppercase tracking-wider mb-2">Live Weather</div>
      <div className="flex items-center gap-3">
        <span className="text-4xl">{icon}</span>
        <div className="flex-1">
          <div className="text-2xl font-bold text-gray-100">{weather.temp_f}°F</div>
          <div className="text-sm text-track-muted capitalize">{weather.description}</div>
          <div className="text-xs text-track-muted">
            Wind {weather.wind_dir} {weather.wind_mph} mph · {weather.humidity}% humidity
          </div>
        </div>
      </div>
      <div className="mt-3 grid grid-cols-2 gap-2 text-xs">
        <div className={`rounded px-2 py-1 font-bold ${isWet ? 'bg-track-blue/20 text-track-blue' : 'bg-track-green/20 text-track-green'}`}>
          DIRT: {weather.track_condition_estimate}
        </div>
        <div className={`rounded px-2 py-1 font-bold ${isWet ? 'bg-track-blue/20 text-track-blue' : 'bg-track-green/20 text-track-green'}`}>
          TURF: {weather.turf_condition_estimate}
        </div>
      </div>
      {weather.precip_mm > 0 && (
        <div className="mt-2 text-xs text-track-blue">
          💧 Precipitation: {weather.precip_mm} mm
        </div>
      )}
    </div>
  )
}
