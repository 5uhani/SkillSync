import React from 'react'
import Sparkline from './Sparkline.jsx'

// Full class strings (not built dynamically) so Tailwind can see them.
const TONES = {
  mint: { tile: 'bg-jade text-sand shadow-mint', stroke: '#2FE6A6', text: 'text-jade' },
  iris: { tile: 'bg-iris text-white shadow-iris', stroke: '#B6ABFF', text: 'text-iris-soft' },
  amber: { tile: 'bg-amber text-sand', stroke: '#F7B955', text: 'text-amber' },
  coral: { tile: 'bg-coral text-sand', stroke: '#FF6B8B', text: 'text-coral' },
  sky: { tile: 'bg-sky text-sand', stroke: '#6BD8F5', text: 'text-sky' },
}

function Ring({ percent, color }) {
  const r = 22
  const c = 2 * Math.PI * r
  return (
    <svg viewBox="0 0 56 56" className="w-14 h-14 -rotate-90" aria-hidden="true">
      <circle cx="28" cy="28" r={r} fill="none" stroke="rgba(23,19,53,0.09)" strokeWidth="5" />
      <circle
        cx="28"
        cy="28"
        r={r}
        fill="none"
        stroke={color}
        strokeWidth="5"
        strokeLinecap="round"
        strokeDasharray={`${(percent / 100) * c} ${c}`}
        style={{ filter: `drop-shadow(0 0 5px ${color})` }}
      />
    </svg>
  )
}

/**
 * icon:      an icon component from Icons.jsx
 * label:     short sentence-case label
 * value:     the big number (string or number)
 * suffix:    optional small unit after the number ("%", "h")
 * note:      one line of supporting text
 * trend:     optional array of numbers for the sparkline
 * ring:      optional 0-100 value; draws a ring instead of a sparkline
 * badge:     optional small pill top-right
 * highlight: give this card the violet-lit treatment (use on one card per row)
 */
export default function StatCard({
  icon: IconCmp,
  label,
  value,
  suffix,
  note,
  trend,
  ring,
  badge,
  tone = 'mint',
  highlight = false,
  valueClass = '',
}) {
  const t = TONES[tone]
  return (
    <div className={`card p-5 overflow-hidden min-w-0 ${highlight ? 'card-iris' : ''}`}>
      <div className="flex items-start justify-between gap-3 mb-6">
        <div
          className={`w-10 h-10 rounded-xl flex items-center justify-center ${
            highlight ? 'bg-iris text-white shadow-iris' : t.tile
          }`}
        >
          {IconCmp && <IconCmp className="w-[18px] h-[18px]" />}
        </div>
        {badge && (
          <span className="text-[11px] font-semibold px-2.5 py-1 rounded-lg bg-ink/5 border border-ink/10 text-ink/80">
            {badge}
          </span>
        )}
      </div>

      <p className="text-xs text-ink/60 mb-1">{label}</p>
      <div className="flex items-end justify-between gap-3">
        <div className="min-w-0">
          <p className={`font-display text-[1.9rem] leading-none font-bold ${valueClass}`}>
            {value}
            {suffix && <span className="text-base font-semibold text-ink/50 ml-0.5">{suffix}</span>}
          </p>
          {note && <p className="text-xs text-ink/50 mt-2">{note}</p>}
        </div>
        {trend && (
          <div className="w-28 h-12 shrink-0 -mr-1">
            <Sparkline data={trend} color={t.stroke} />
          </div>
        )}
        {typeof ring === 'number' && <Ring percent={ring} color={t.stroke} />}
      </div>
    </div>
  )
}
