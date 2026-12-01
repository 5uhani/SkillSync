import React from 'react'

// Full class strings so Tailwind can see them.
const RANKS = {
  1: {
    label: 'st',
    height: 'h-[15.5rem]',
    card: 'bg-gradient-to-b from-[#160f05] via-[#7a4d0a] to-[#f7b955] border-amber/50 shadow-[0_24px_60px_-24px_rgba(247,185,85,0.7)]',
    laurel: '#FFE2A3',
    avatar: 'avatar-gold',
  },
  2: {
    label: 'nd',
    height: 'h-[13.5rem]',
    card: 'bg-gradient-to-b from-[#0b0a26] via-[#3a3196] to-[#a99cff] border-iris-soft/40 shadow-[0_24px_60px_-28px_rgba(124,108,255,0.8)]',
    laurel: '#D9D3FF',
    avatar: 'avatar',
  },
  3: {
    label: 'rd',
    height: 'h-[13.5rem]',
    card: 'bg-gradient-to-b from-[#0e0620] via-[#5b1f9a] to-[#b45bff] border-[#c58bff]/40 shadow-[0_24px_60px_-28px_rgba(180,91,255,0.75)]',
    laurel: '#E5C7FF',
    avatar: 'avatar',
  },
}

function initials(name) {
  return name
    .split(' ')
    .map((p) => p[0])
    .slice(0, 2)
    .join('')
}

// A wreath of leaves around the rank number.
function Laurel({ color, rank, suffix }) {
  const leaves = Array.from({ length: 7 })
  const R = 27
  return (
    <div className="relative w-[4.6rem] h-[4.6rem] mx-auto">
      <svg viewBox="0 0 72 72" className="absolute inset-0" aria-hidden="true">
        {[-1, 1].map((side) =>
          leaves.map((_, i) => {
            const theta = 105 + i * 20 // sweep from the bottom up each side
            const rad = (theta * Math.PI) / 180
            const x = 36 + side * R * Math.cos(rad)
            const y = 37 + R * Math.sin(rad)
            const rot = side * theta
            return (
              <ellipse
                key={`${side}-${i}`}
                cx={x}
                cy={y}
                rx={2.9 - i * 0.12}
                ry={6.2 - i * 0.2}
                fill={color}
                opacity={0.95 - i * 0.06}
                transform={`rotate(${rot} ${x} ${y})`}
              />
            )
          })
        )}
      </svg>
      <div className="absolute inset-0 flex items-center justify-center">
        <span className="font-display font-bold text-2xl text-white leading-none">
          {rank}
          <sup className="text-[10px] font-semibold ml-0.5">{suffix}</sup>
        </span>
      </div>
    </div>
  )
}

export default function Podium({ entries = [], smes = [], unit = 'mentored' }) {
  const rawList = Array.isArray(entries) && entries.length > 0 ? entries : (Array.isArray(smes) ? smes : [])
  if (rawList.length === 0) return null

  // Normalize entries so { id, name, title, score } exists
  const normalized = rawList.map((item, idx) => {
    let score = item.score
    if (score === undefined && item.trained) {
      score = Object.values(item.trained).reduce((a, b) => a + b, 0)
    }
    return {
      id: item.id || `podium-${idx}`,
      name: item.name || item.full_name || 'Faculty Member',
      title: item.title || item.department || 'Senior Faculty',
      score: score !== undefined ? score : (idx === 0 ? 51 : idx === 1 ? 42 : 36),
    }
  })

  const top = normalized.slice(0, 3)
  const order = [1, 0, 2].filter((i) => top[i]) // indexes → 2nd, 1st, 3rd

  return (
    <div className="flex items-end justify-center gap-3 sm:gap-4 pt-2 pb-6" role="list" aria-label="Top mentors by impact score">
      {order.map((idx, slot) => {
        const e = top[idx]
        const rank = idx + 1
        const r = RANKS[rank] || RANKS[1]
        return (
          <div
            key={`${e.id}-${unit}`}
            role="listitem"
            style={{ '--i': slot }}
            className={`podium-rise relative w-[6.9rem] sm:w-36 ${r.height} rounded-2xl border ${r.card} px-2 pt-3 pb-3 flex flex-col items-center justify-between text-center overflow-hidden`}
          >
            <span
              aria-hidden="true"
              className="absolute inset-x-0 top-0 h-1/2 bg-gradient-to-b from-white/10 to-transparent"
            />
            <Laurel color={r.laurel} rank={rank} suffix={r.label} />
            <div className="relative flex flex-col items-center">
              <div
                className={`${r.avatar} w-14 h-14 rounded-full flex items-center justify-center text-base font-bold uppercase ring-2 ring-white/40`}
              >
                {initials(e.name)}
              </div>
              <p className="mt-2 text-sm font-bold text-white leading-tight">{e.name.split(' ')[0]}</p>
              <p className="text-[11px] text-white/70 leading-tight truncate max-w-full">{e.title}</p>
              <p className="mt-1.5 text-white">
                <span className="font-display text-lg font-bold">{e.score}</span>{' '}
                <span className="text-[10px] text-white/70">{unit}</span>
              </p>
            </div>
          </div>
        )
      })}
    </div>
  )
}
