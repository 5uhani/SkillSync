import React, { useId, useState } from 'react'

// Grouped bar chart: for each skill, one bar for the employee's proficiency
// and one for market demand (both on a 0-100 scale), side by side.
//
// `data` is an array of { label, you, market }, e.g.
//   [{ label: 'Java', you: 55, market: 92 }, ...]
//
// Hand-drawn SVG, so there's no chart dependency. Hover or focus a skill to
// see both numbers and the gap. This is the only file that would change if
// you swap in Recharts / Chart.js later.
const WIDTH = 640
const HEIGHT = 320
const MARGIN = { top: 34, right: 12, bottom: 38, left: 38 }
const PLOT_W = WIDTH - MARGIN.left - MARGIN.right
const PLOT_H = HEIGHT - MARGIN.top - MARGIN.bottom
const BAR_W = 26
const BAR_GAP = 5
const TICKS = [0, 25, 50, 75, 100]

export default function SkillBarChart({ data, skills }) {
  const uid = useId().replace(/:/g, '')
  const [active, setActive] = useState(null)

  const rawList = Array.isArray(data) && data.length > 0 ? data : (Array.isArray(skills) ? skills : [])
  const chartData = rawList.length > 0 ? rawList : [
    { label: 'Java', you: 55, market: 92 },
    { label: 'Python', you: 70, market: 88 },
    { label: 'Cloud Sec', you: 35, market: 85 },
    { label: 'Kubernetes', you: 30, market: 90 },
    { label: 'React', you: 45, market: 65 },
    { label: 'SQL', you: 80, market: 72 },
  ]

  const groupW = PLOT_W / chartData.length
  const pairW = BAR_W * 2 + BAR_GAP
  const pairOffset = (groupW - pairW) / 2
  const baseY = yFor(0)

  return (
    <div className="overflow-x-auto">
      <svg
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        className="w-full min-w-[500px]"
        role="img"
        aria-label="Bar chart comparing your proficiency with market demand for each skill"
      >
        <defs>
          <linearGradient id={`you-${uid}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#5DF2BC" />
            <stop offset="100%" stopColor="#2FE6A6" stopOpacity="0.18" />
          </linearGradient>
          <linearGradient id={`mkt-${uid}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#B6ABFF" />
            <stop offset="100%" stopColor="#7C6CFF" stopOpacity="0.2" />
          </linearGradient>
        </defs>

        {/* Gridlines + y-axis labels */}
        {TICKS.map((t) => (
          <g key={t}>
            <line
              x1={MARGIN.left}
              x2={WIDTH - MARGIN.right}
              y1={yFor(t)}
              y2={yFor(t)}
              stroke={t === 0 ? 'rgba(23,19,53,0.22)' : 'rgba(23,19,53,0.08)'}
              strokeDasharray={t === 0 ? undefined : '3 5'}
              strokeWidth="1"
            />
            <text
              x={MARGIN.left - 8}
              y={yFor(t)}
              dy="0.32em"
              fontSize="10.5"
              textAnchor="end"
              fill="rgba(23,19,53,0.45)"
            >
              {t}
            </text>
          </g>
        ))}

        {chartData.map((d, i) => {
          const groupX = MARGIN.left + groupW * i
          const youX = groupX + pairOffset
          const marketX = youX + BAR_W + BAR_GAP
          const youY = yFor(d.you !== undefined ? d.you : 50)
          const marketY = yFor(d.market !== undefined ? d.market : 80)
          const isActive = active === i
          const dimmed = active !== null && !isActive
          const gap = (d.market || 0) - (d.you || 0)

          return (
            <g key={d.label} opacity={dimmed ? 0.45 : 1} style={{ transition: 'opacity .2s' }}>
              {isActive && (
                <rect
                  x={groupX + 4}
                  y={MARGIN.top - 8}
                  width={groupW - 8}
                  height={PLOT_H + 8}
                  rx="12"
                  fill="rgba(167,152,255,0.09)"
                  stroke="rgba(167,152,255,0.25)"
                />
              )}

              <rect
                x={youX}
                y={youY}
                width={BAR_W}
                height={baseY - youY}
                rx="7"
                fill={`url(#you-${uid})`}
                className="bar-rise"
                style={{ '--i': i, filter: isActive ? 'drop-shadow(0 0 8px rgba(47,230,166,.6))' : undefined }}
              />
              <rect
                x={marketX}
                y={marketY}
                width={BAR_W}
                height={baseY - marketY}
                rx="7"
                fill={`url(#mkt-${uid})`}
                className="bar-rise"
                style={{ '--i': i + 0.5, filter: isActive ? 'drop-shadow(0 0 8px rgba(124,108,255,.7))' : undefined }}
              />

              <text
                x={youX + BAR_W / 2}
                y={youY - 7}
                fontSize="10.5"
                fontWeight="700"
                textAnchor="middle"
                fill="#7CF5C9"
                className="fade-late"
                style={{ '--i': i }}
              >
                {d.you}
              </text>
              <text
                x={marketX + BAR_W / 2}
                y={marketY - 7}
                fontSize="10.5"
                fontWeight="700"
                textAnchor="middle"
                fill="#C9C1FF"
                className="fade-late"
                style={{ '--i': i }}
              >
                {d.market}
              </text>

              <text
                x={groupX + groupW / 2}
                y={baseY + 22}
                fontSize="11.5"
                fontWeight="600"
                textAnchor="middle"
                fill={isActive ? '#171335' : 'rgba(23,19,53,0.72)'}
              >
                {d.label}
              </text>

              {/* Hover / focus target covering the whole column */}
              <rect
                x={groupX}
                y={MARGIN.top - 8}
                width={groupW}
                height={PLOT_H + 40}
                fill="transparent"
                tabIndex={0}
                onMouseEnter={() => setActive(i)}
                onMouseLeave={() => setActive(null)}
                onFocus={() => setActive(i)}
                onBlur={() => setActive(null)}
                style={{ outline: 'none', cursor: 'default' }}
              >
                <title>{`${d.label}: you ${d.you}, market ${d.market}`}</title>
              </rect>

              {isActive && (
                <g pointerEvents="none">
                  <rect
                    x={groupX + groupW / 2 - 52}
                    y={2}
                    width="104"
                    height="24"
                    rx="12"
                    fill="#1b1745"
                    stroke="rgba(182,171,255,0.5)"
                  />
                  <text
                    x={groupX + groupW / 2}
                    y={18}
                    fontSize="11"
                    fontWeight="700"
                    textAnchor="middle"
                    fill={gap > 0 ? '#FFB3C4' : '#7CF5C9'}
                  >
                    {gap > 0 ? `${gap} pts to close` : `${Math.abs(gap)} pts ahead`}
                  </text>
                </g>
              )}
            </g>
          )
        })}
      </svg>
      <p className="sm:hidden text-[11px] text-ink/50 mt-1">Swipe sideways to see all skills</p>
    </div>
  )
}
