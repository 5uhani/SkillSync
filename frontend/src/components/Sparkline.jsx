import React, { useId } from 'react'

// Catmull-Rom → cubic Bézier, so the line is smooth without a chart library.
export function smoothPath(points, tension = 0.18) {
  if (points.length < 2) return ''
  let d = `M${points[0][0]},${points[0][1]}`
  for (let i = 0; i < points.length - 1; i++) {
    const p0 = points[i - 1] || points[i]
    const p1 = points[i]
    const p2 = points[i + 1]
    const p3 = points[i + 2] || p2
    const c1x = p1[0] + (p2[0] - p0[0]) * tension
    const c1y = p1[1] + (p2[1] - p0[1]) * tension
    const c2x = p2[0] - (p3[0] - p1[0]) * tension
    const c2y = p2[1] - (p3[1] - p1[1]) * tension
    d += ` C${c1x},${c1y} ${c2x},${c2y} ${p2[0]},${p2[1]}`
  }
  return d
}

// data: array of numbers. Stretches to fill its parent (give the parent a size).
export default function Sparkline({ data, color = '#2FE6A6' }) {
  const id = useId().replace(/:/g, '')
  const W = 120
  const H = 48
  const pad = 4
  const min = Math.min(...data)
  const max = Math.max(...data)
  const span = max - min || 1
  const pts = data.map((v, i) => [
    pad + (i / (data.length - 1)) * (W - pad * 2),
    H - pad - ((v - min) / span) * (H - pad * 2 - 6),
  ])
  const line = smoothPath(pts)
  const area = `${line} L${pts[pts.length - 1][0]},${H} L${pts[0][0]},${H} Z`

  return (
    <svg
      viewBox={`0 0 ${W} ${H}`}
      preserveAspectRatio="none"
      className="w-full h-full overflow-visible"
      aria-hidden="true"
    >
      <defs>
        <linearGradient id={`sg-${id}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={color} stopOpacity="0.32" />
          <stop offset="100%" stopColor={color} stopOpacity="0" />
        </linearGradient>
      </defs>
      <path d={area} fill={`url(#sg-${id})`} />
      <path
        d={line}
        fill="none"
        stroke={color}
        strokeWidth="2"
        strokeLinecap="round"
        pathLength="1"
        vectorEffect="non-scaling-stroke"
        className="spark-draw"
        style={{ filter: `drop-shadow(0 0 5px ${color})` }}
      />
    </svg>
  )
}
