import React from 'react'

const FLAG_COLOR = { '★': 'text-track-gold', '◎': 'text-track-blue', '✗': 'text-track-red', '?': 'text-track-muted' }
const CONF_STARS = { HIGH: '⭐⭐⭐', MEDIUM: '⭐⭐', LOW: '⭐' }

export default function QuickCard({ races, onSelectRace, activeRace }) {
  return (
    <div className="card">
      <div className="text-xs text-track-muted uppercase tracking-wider mb-3">Quick Card — All Races</div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-track-muted text-xs border-b border-track-border">
              <th className="text-left py-1 pr-3">Race</th>
              <th className="text-left py-1 pr-3">Type / Dist</th>
              <th className="text-left py-1 pr-3">WIN Pick</th>
              <th className="text-left py-1 pr-3">ML</th>
              <th className="text-left py-1 pr-3">Wet</th>
              <th className="text-left py-1 pr-3">Alt</th>
              <th className="text-left py-1 pr-3">Alt ML</th>
              <th className="text-left py-1 pr-3">Conf</th>
              <th className="text-left py-1">Best Bet</th>
            </tr>
          </thead>
          <tbody>
            {races.map(r => {
              const w = r.win_pick
              const a = r.alt_pick
              const surf = r.surface === 'D' ? 'DIRT' : 'TURF'
              const bet  = r.bet_recommendations?.find(b => ['WIN','WIN/PLACE','EXACTA BOX','TRIFECTA BOX'].includes(b.bet_type))
              return (
                <tr
                  key={r.race_num}
                  onClick={() => onSelectRace(r.race_num)}
                  className={`border-b border-track-border/40 cursor-pointer hover:bg-track-gold/5 transition-colors
                    ${activeRace === r.race_num ? 'bg-track-gold/10' : ''}`}
                >
                  <td className="py-2 pr-3 font-bold text-track-gold">R{r.race_num}</td>
                  <td className="py-2 pr-3 text-track-muted text-xs">
                    {surf} {Math.round(r.distance / 220 * 10) / 10}F
                  </td>
                  <td className="py-2 pr-3 font-bold text-gray-100">{w?.horse?.name ?? '—'}</td>
                  <td className="py-2 pr-3 text-track-gold">{w?.horse?.ml_odds?.toFixed(1)}</td>
                  <td className={`py-2 pr-3 font-bold ${FLAG_COLOR[w?.offtrack_flag] || ''}`}>
                    {w?.offtrack_flag}
                  </td>
                  <td className="py-2 pr-3 text-track-muted">{a?.horse?.name ?? '—'}</td>
                  <td className="py-2 pr-3 text-track-muted text-xs">{a?.horse?.ml_odds?.toFixed(1)}</td>
                  <td className="py-2 pr-3">
                    <span className={`text-xs ${
                      r.confidence === 'HIGH' ? 'text-track-green' :
                      r.confidence === 'MEDIUM' ? 'text-track-orange' : 'text-track-red'
                    }`}>
                      {CONF_STARS[r.confidence]}
                    </span>
                  </td>
                  <td className="py-2 text-xs text-track-purple">{bet?.bet_type ?? '—'}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
