import React from 'react'

// Two overlapping discs: "your skills" (mint) meeting "the market" (violet).
export default function Logo({ size = 28 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true">
      <circle cx="12" cy="16" r="9" fill="#2FE6A6" opacity="0.95" />
      <circle cx="20" cy="16" r="9" fill="#7C6CFF" opacity="0.95" style={{ mixBlendMode: 'screen' }} />
    </svg>
  )
}
