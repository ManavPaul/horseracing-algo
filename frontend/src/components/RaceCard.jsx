import React, { useState } from 'react'
import BetPanel from './BetPanel'
import HorseTable from './HorseTable'

export default function RaceCard({ race, isWet }) {
  const [tab, setTab] = useState('picks')
  const surf = race.surface === 'D' ? 'DIRT' : 'TURF'
  const furlongs = Math.round(race.distance / 220 * 10) / 10

  const confColor = {
    HIGH: 'text-track-green border-track-green/40 bg-track-green/10',
    MEDIUM: 'text-track-orange border-track-orange/40 bg-track-orange/10',
    LOW: 'text-track-red border-track-red/40 bg-track-red/10',
  }[race.confidence] || ''

  const confStars = { HIGH: '⭐⭐⭐', MEDIUM: '⭐⭐', LOW: '⭐' }[race.confidence]

  return (
    <div className="card space-y-4">
      {/* Race header */}
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <div className="flex items-center gap-3">
            <span className="text-3xl font-black text-track-gold">RACE {race.race_num}</span>
            <span className={`border rounded-full px-3 py-0.5 text-sm font-bold ${confColor}`}>
              {confStars} {race.confidence}
            </span>
            {isWet && <span className="text-track-blue text-sm font-bold">💧 WET</span>}
          </div>
          <div className="text-track-muted text-sm mt-1">
            {furlongs}F {surf} · {race.race_type} · Purse ${race.purse?.toLocaleString()}
          </div>
          {race.post_time && (
            <div className="text-track-gold text-xs mt-1">🕐 Post: {race.post_time}</div>
          )}
        </div>

        {/* Top 3 badges */}
        <div className="flex gap-2 flex-wrap">
          <PickBadge label="WIN" pick={race.win_pick} color="track-gold" />
          <PickBadge label="ALT" pick={race.alt_pick} color="track-blue" />
          {race.show_pick && <PickBadge label="3RD" pick={race.show_pick} color="track-purple" />}
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 border-b border-track-border">
        {['picks', 'bets', 'field'].map(t => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-4 py-2 text-sm font-bold transition-all border-b-2 -mb-px ${
              tab === t
                ? 'border-track-gold text-track-gold'
                : 'border-transparent text-track-muted hover:text-gray-300'
            }`}
          >
            {t === 'picks' ? '🎯 Picks' : t === 'bets' ? '💰 Bets' : '📋 Full Field'}
          </button>
        ))}
      </div>

      {/* Tab content */}
      {tab === 'picks' && <PicksTab race={race} isWet={isWet} />}
      {tab === 'bets' && <BetPanel recommendations={race.bet_recommendations} isWet={isWet} />}
      {tab === 'field' && <HorseTable picks={race.picks} isWet={isWet} />}
    </div>
  )
}

function PickBadge({ label, pick, color }) {
  if (!pick) return null
  const flagColor = { '★': 'text-track-gold', '◎': 'text-track-blue', '✗': 'text-track-red', '?': 'text-track-muted' }
  return (
    <div className={`border border-${color}/40 bg-${color}/10 rounded-lg px-3 py-2 text-center min-w-[100px]`}>
      <div className={`text-xs text-${color} font-bold`}>{label}</div>
      <div className="text-white font-bold text-sm leading-tight">{pick.horse?.name}</div>
      <div className="text-track-muted text-xs">
        ML {pick.horse?.ml_odds?.toFixed(1)} &nbsp;
        <span className={flagColor[pick.offtrack_flag]}>{pick.offtrack_flag}</span>
      </div>
      <div className="text-xs text-track-muted">Score: {pick.total_score?.toFixed(1)}</div>
    </div>
  )
}

function PicksTab({ race, isWet }) {
  const top3 = race.picks?.slice(0, 3) || []
  return (
    <div className="space-y-3">
      {top3.map((p, i) => {
        const labels = ['🏆 WIN PICK', '🥈 ALT PICK', '🥉 SHOW PICK']
        const colors = ['border-track-gold/60', 'border-track-blue/40', 'border-track-purple/40']
        const bd = p.score_breakdown || {}
        return (
          <div key={p.horse.name} className={`border rounded-xl p-4 ${colors[i]}`}>
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="text-xs text-track-muted uppercase">{labels[i]}</div>
                <div className="text-xl font-black text-gray-100">{p.horse.name}</div>
                <div className="text-sm text-track-muted">
                  P{p.horse.post} · ML {p.horse.ml_odds.toFixed(1)} · {p.horse.trainer} / {p.horse.jockey}
                </div>
                <div className="text-xs text-track-muted mt-0.5">
                  Age {p.horse.age}{p.horse.sex} · {p.horse.weight}lbs · DRF Rating {p.horse.drf_rating?.toFixed(1)}
                </div>
              </div>
              <div className="text-right">
                <div className="text-2xl font-black text-track-gold">{p.total_score.toFixed(1)}</div>
                <div className="text-xs text-track-muted">score</div>
                <WetFlag flag={p.offtrack_flag} />
              </div>
            </div>

            {/* Score breakdown bars */}
            <div className="mt-3 grid grid-cols-2 gap-x-4 gap-y-1.5 text-xs">
              {Object.entries(bd).filter(([k]) => k !== 'offtrack' || isWet).map(([key, val]) => (
                <ScoreBar key={key} label={key} value={val} isWet={isWet} factorKey={key} />
              ))}
            </div>

            {/* Past races */}
            {p.horse.past_races?.length > 0 && (
              <div className="mt-3 text-xs text-track-muted space-y-0.5">
                <div className="font-bold text-gray-400 mb-1">Recent Form:</div>
                {p.horse.past_races.slice(0, 4).map((pr, j) => (
                  <div key={j} className="flex gap-3">
                    <span className="text-track-muted w-20">{pr.date}</span>
                    <span className="w-8">{pr.track}</span>
                    <span className={`w-4 font-bold ${pr.finish === 1 ? 'text-track-gold' : pr.finish <= 3 ? 'text-track-green' : 'text-track-muted'}`}>
                      {pr.finish === 99 ? '—' : pr.finish}
                    </span>
                    <span className="text-track-muted">{pr.race_class}</span>
                    <span className={`${['SY','MY'].includes(pr.condition) ? 'text-track-blue font-bold' : ''}`}>
                      {pr.condition}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}

function ScoreBar({ label, value, isWet, factorKey }) {
  const labelMap = {
    rating: 'DRF Rating', morning_line: 'Morning Line', connections: 'Trainer/Jockey',
    form: 'Recent Form', class_drop: 'Class Drop', surface_dist: 'Surface/Dist',
    freshness: 'Freshness', offtrack: 'Wet Track',
  }
  const highlight = factorKey === 'offtrack' && isWet
  const barColor = value >= 75 ? 'bg-track-green' : value >= 50 ? 'bg-track-gold' : value >= 25 ? 'bg-track-orange' : 'bg-track-red'

  return (
    <div className={`${highlight ? 'col-span-2 border border-track-blue/40 rounded p-1' : ''}`}>
      <div className="flex justify-between mb-0.5">
        <span className={highlight ? 'text-track-blue font-bold' : 'text-track-muted'}>{labelMap[label] || label}</span>
        <span className="font-bold">{value?.toFixed(0)}</span>
      </div>
      <div className="h-1.5 bg-track-border rounded-full overflow-hidden">
        <div className={`h-full ${barColor} rounded-full transition-all`} style={{ width: `${value}%` }} />
      </div>
    </div>
  )
}

function WetFlag({ flag }) {
  const map = {
    '★': { label: 'WON WET',  color: 'text-track-gold  bg-track-gold/10  border-track-gold/40' },
    '◎': { label: 'ITM WET',  color: 'text-track-blue  bg-track-blue/10  border-track-blue/40' },
    '✗': { label: 'STRUGGLED',color: 'text-track-red   bg-track-red/10   border-track-red/40'  },
    '?': { label: 'NO DATA',  color: 'text-track-muted bg-track-border   border-track-border'  },
  }
  const m = map[flag]
  if (!m) return null
  return (
    <div className={`mt-1 text-xs border rounded px-1.5 py-0.5 font-bold ${m.color}`}>
      {flag} {m.label}
    </div>
  )
}
