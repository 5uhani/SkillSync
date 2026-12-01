import React from 'react'

// A progress meter drawn as a ruler of ticks (every 4th tick is taller),
// borrowed from the slider in the reference design.
// `color` is a full Tailwind background class, e.g. "bg-jade".
export default function TickMeter({ value, color = 'bg-jade', ticks = 36, label }) {
  const filled = Math.round((value / 100) * ticks)
  return (
    <div
      className="flex items-end gap-[3px] h-5"
      role="img"
      aria-label={label || `${value}% complete`}
    >
      {Array.from({ length: ticks }).map((_, i) => {
        const on = i < filled
        const tall = i % 4 === 0
        return (
          <span
            key={i}
            className={`flex-1 rounded-full ${tall ? 'h-5' : 'h-3'} ${
              on ? `${color} opacity-100` : 'bg-ink/10'
            }`}
          />
        )
      })}
    </div>
  )
}
