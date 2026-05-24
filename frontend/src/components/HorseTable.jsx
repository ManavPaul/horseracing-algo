import React from 'react'

const FLAG_COLOR = {
  '★': 'text-track-gold font-bold',
  '◎': 'text-track-blue font-bold',
  '✗': 'text-track-red',
  '?': 'text-track-muted',
}

export default function HorseTable({ picks, isWet }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-xs">
        <thead>
          <tr className="text-track-muted border-b border-track-border">
            <th className="text-left py-1.5 pr-2">#</th>
            <th className="text-left py-1.5 pr-2">Horse</th>
            <th className="text-right py-1.5 pr-2">Score</th>
            <th className="text-right py-1.5 pr-2">ML</th>
            <th className="text-center py-1.5 pr-2">Wet</th>
            <th className="text-right py-1.5 pr-2">Rtg</th>
            <th className="text-right py-1.5 pr-2">Conn</th>
            <th className="text-right py-1.5 pr-2">Form</th>
            <th className="text-right py-1.5 pr-2">Class</th>
            {isWet && <th className="text-right py-1.5 pr-2">Off✓</th>}
            <th className="text-left py-1.5">Trainer / Jockey</th>
          </tr>
        </thead>
        <tbody>
          {picks?.map((p, i) => {
            const h = p.horse
            const bd = p.score_breakdown || {}
            const rowBg = i === 0 ? 'bg-track-gold/8' : i === 1 ? 'bg-track-blue/5' : ''
            return (
              <tr key={h.name} className={`border-b border-track-border/30 ${rowBg}`}>
                <td className="py-1.5 pr-2 text-track-muted">P{h.post}</td>
                <td className="py-1.5 pr-2 font-bold text-gray-100">
                  {h.name}
                  {p.is_scratched && <span className="ml-1 text-track-red text-xs">[SCR]</span>}
                </td>
                <td className="py-1.5 pr-2 text-right font-bold text-track-gold">{p.total_score.toFixed(1)}</td>
                <td className="py-1.5 pr-2 text-right">{h.ml_odds.toFixed(1)}</td>
                <td className={`py-1.5 pr-2 text-center ${FLAG_COLOR[p.offtrack_flag] || ''}`}>
                  {p.offtrack_flag}
                </td>
                <td className="py-1.5 pr-2 text-right text-track-muted">{bd.rating?.toFixed(0)}</td>
                <td className="py-1.5 pr-2 text-right text-track-muted">{bd.connections?.toFixed(0)}</td>
                <td className="py-1.5 pr-2 text-right text-track-muted">{bd.form?.toFixed(0)}</td>
                <td className="py-1.5 pr-2 text-right text-track-muted">{bd.class_drop?.toFixed(0)}</td>
                {isWet && <td className="py-1.5 pr-2 text-right text-track-muted">{bd.offtrack?.toFixed(0)}</td>}
                <td className="py-1.5 text-track-muted truncate max-w-[200px]">
                  {h.trainer_win_pct > 0 ? (
                    <span className="text-track-green">{h.trainer}</span>
                  ) : h.trainer} / {h.jockey}
                  {h.trainer_win_pct > 0 && (
                    <span className="ml-1 text-track-green">({h.trainer_win_pct}%)</span>
                  )}
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}
