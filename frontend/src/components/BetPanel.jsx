import React from 'react'

const BET_ICONS = {
  'WIN': '🏆', 'WIN/PLACE': '🥇', 'PLACE': '🥈', 'SHOW': '🥉',
  'EXACTA BOX': '🔄', 'EXACTA KEY': '🔑', 'TRIFECTA BOX': '🎯',
  'TRIFECTA KEY': '🗝️', '⚠ WET TRACK ALERT': '⚠️',
}

const BET_COLORS = {
  WIN:           'border-track-gold   bg-track-gold/10',
  'WIN/PLACE':   'border-track-gold   bg-track-gold/8',
  PLACE:         'border-track-blue   bg-track-blue/10',
  SHOW:          'border-track-purple bg-track-purple/10',
  'EXACTA BOX':  'border-track-green  bg-track-green/10',
  'EXACTA KEY':  'border-track-green  bg-track-green/8',
  'TRIFECTA BOX':'border-track-orange bg-track-orange/10',
  'TRIFECTA KEY':'border-track-orange bg-track-orange/8',
  '⚠ WET TRACK ALERT': 'border-track-blue bg-track-blue/10',
}

const UNIT_LABEL = { 1: '$5–10', 2: '$10–20', 3: '$20–50' }

export default function BetPanel({ recommendations, isWet }) {
  if (!recommendations?.length) return (
    <div className="text-track-muted text-sm text-center py-4">No bet recommendations generated.</div>
  )

  // Sort: WIN first, then exacta, then trifecta, then alerts
  const order = ['WIN', 'WIN/PLACE', 'PLACE', 'EXACTA BOX', 'EXACTA KEY', 'TRIFECTA BOX', 'TRIFECTA KEY', '⚠ WET TRACK ALERT']
  const sorted = [...recommendations].sort((a, b) => {
    const ai = order.indexOf(a.bet_type)
    const bi = order.indexOf(b.bet_type)
    return (ai === -1 ? 99 : ai) - (bi === -1 ? 99 : bi)
  })

  // Find the primary recommended bet
  const primary = sorted.find(r => ['WIN', 'WIN/PLACE', 'EXACTA BOX', 'TRIFECTA BOX'].includes(r.bet_type))

  return (
    <div className="space-y-3">
      {/* Recommended bet banner */}
      {primary && (
        <div className="rounded-xl border border-track-gold bg-track-gold/5 p-4">
          <div className="text-xs text-track-gold uppercase tracking-wider font-bold mb-1">⭐ Recommended Bet</div>
          <div className="flex items-center gap-3">
            <span className="text-3xl">{BET_ICONS[primary.bet_type] || '💰'}</span>
            <div>
              <div className="text-xl font-black text-white">{primary.bet_type}</div>
              <div className="text-track-gold font-bold text-sm">{primary.horses.join(' / ')}</div>
              <div className="text-track-muted text-xs mt-0.5">{primary.reasoning}</div>
            </div>
            <div className="ml-auto text-right">
              <div className="text-sm font-bold text-white">{UNIT_LABEL[primary.unit_size] ?? ''}</div>
              <div className="text-xs text-track-muted">{primary.recommended_pool}</div>
              {primary.is_value && (
                <div className="text-xs text-track-green font-bold mt-0.5">✓ VALUE BET</div>
              )}
              {primary.min_odds && (
                <div className="text-xs text-track-muted">Min odds: {primary.min_odds}:1</div>
              )}
            </div>
          </div>
          {primary.value_note && (
            <div className="mt-2 text-xs text-track-muted border-t border-track-border/40 pt-2">{primary.value_note}</div>
          )}
        </div>
      )}

      {/* All recommendations */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {sorted.map((rec, i) => (
          <div key={i} className={`border rounded-xl p-3 ${BET_COLORS[rec.bet_type] || 'border-track-border'}`}>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-lg">{BET_ICONS[rec.bet_type] || '💰'}</span>
              <span className="font-bold text-sm text-gray-100">{rec.bet_type}</span>
              <ConfBadge conf={rec.confidence} />
              {rec.is_value && <span className="text-xs text-track-green font-bold ml-auto">VALUE</span>}
            </div>
            <div className="text-track-gold text-sm font-bold">{rec.horses.join(' → ')}</div>
            <div className="text-track-muted text-xs mt-1">{rec.reasoning}</div>
            <div className="flex gap-2 mt-2 text-xs text-track-muted">
              <span>{rec.recommended_pool}</span>
              {rec.min_odds && <span>· Min {rec.min_odds}:1</span>}
              <span>· {UNIT_LABEL[rec.unit_size] ?? rec.unit_size + 'u'}</span>
            </div>
            {rec.value_note && (
              <div className="mt-1 text-xs text-track-blue">{rec.value_note}</div>
            )}
          </div>
        ))}
      </div>

      {/* Bet type guide */}
      <details className="text-xs text-track-muted">
        <summary className="cursor-pointer hover:text-gray-300 transition-colors">📘 Bet type guide</summary>
        <div className="mt-2 space-y-1 pl-2 border-l border-track-border">
          <p><strong className="text-gray-300">WIN</strong> — horse must finish 1st</p>
          <p><strong className="text-gray-300">WIN/PLACE</strong> — win bet + place hedge (finish 1st or 2nd)</p>
          <p><strong className="text-gray-300">EXACTA BOX</strong> — both horses can finish 1st/2nd in either order</p>
          <p><strong className="text-gray-300">EXACTA KEY</strong> — key horse must win; others fill 2nd</p>
          <p><strong className="text-gray-300">TRIFECTA BOX</strong> — 3 horses can finish 1st/2nd/3rd in any order (6 combos)</p>
          <p><strong className="text-gray-300">TRIFECTA KEY</strong> — key horse on top; other two fill 2nd & 3rd</p>
          <p><strong className="text-gray-300">FIXED</strong> — lock in stated odds (available on select platforms)</p>
          <p><strong className="text-gray-300">PARIMUTUEL</strong> — odds determined by pool at post time</p>
        </div>
      </details>
    </div>
  )
}

function ConfBadge({ conf }) {
  const map = {
    HIGH:   'badge-high',
    MEDIUM: 'badge-medium',
    LOW:    'badge-low',
  }
  return <span className={map[conf] || 'badge-low'}>{conf}</span>
}
