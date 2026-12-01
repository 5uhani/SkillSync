import React from 'react'
import {
  Chart as ChartJS,
  RadialLinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
  Legend
} from 'chart.js'
import { Radar } from 'react-chartjs-2'

ChartJS.register(
  RadialLinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
  Legend
)

export default function SkillRadarChart({
  skills = [],
  title = 'Skill Competency Radar',
  subtitle = 'Current vs. Target vs. Market Benchmark'
}) {
  const defaultLabels = ['Java', 'Python', 'Kubernetes', 'Cloud Sec', 'React', 'SQL']
  const labels = skills.length > 0 ? skills.map((s) => s.label || s.skill_name || s.name) : defaultLabels

  const currentData = skills.length > 0
    ? skills.map((s) => s.you !== undefined ? s.you : (s.current_level || s.level || 3) * 20)
    : [55, 70, 30, 35, 45, 80]

  const targetData = skills.length > 0
    ? skills.map((s) => s.target !== undefined ? s.target : (s.target_level || 4) * 20)
    : [85, 85, 80, 80, 75, 85]

  const marketData = skills.length > 0
    ? skills.map((s) => s.market !== undefined ? s.market : (s.market_demand || 85))
    : [92, 88, 85, 90, 70, 75]

  const data = {
    labels,
    datasets: [
      {
        label: 'Your Current Level',
        data: currentData,
        backgroundColor: 'rgba(99, 102, 241, 0.25)', // Iris
        borderColor: '#6366f1',
        borderWidth: 2,
        pointBackgroundColor: '#6366f1',
        pointBorderColor: '#fff',
        pointHoverBackgroundColor: '#fff',
        pointHoverBorderColor: '#6366f1',
        pointRadius: 4,
      },
      {
        label: 'Target Competency',
        data: targetData,
        backgroundColor: 'rgba(16, 185, 129, 0.15)', // Jade / Emerald
        borderColor: '#10b981',
        borderWidth: 2,
        borderDash: [4, 4],
        pointBackgroundColor: '#10b981',
        pointBorderColor: '#fff',
        pointHoverBackgroundColor: '#fff',
        pointHoverBorderColor: '#10b981',
        pointRadius: 3,
      },
      {
        label: '2026 Market Demand',
        data: marketData,
        backgroundColor: 'rgba(56, 189, 248, 0.10)', // Sky
        borderColor: '#38bdf8',
        borderWidth: 1.5,
        pointBackgroundColor: '#38bdf8',
        pointBorderColor: '#fff',
        pointHoverBackgroundColor: '#fff',
        pointHoverBorderColor: '#38bdf8',
        pointRadius: 3,
      },
    ],
  }

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      r: {
        angleLines: {
          color: 'rgba(255, 255, 255, 0.08)',
        },
        grid: {
          color: 'rgba(255, 255, 255, 0.08)',
        },
        pointLabels: {
          color: 'rgba(255, 255, 255, 0.85)',
          font: {
            size: 11,
            family: 'Outfit, Inter, sans-serif',
            weight: '600',
          },
        },
        ticks: {
          display: false,
          stepSize: 20,
          backdropColor: 'transparent',
        },
        suggestedMin: 0,
        suggestedMax: 100,
      },
    },
    plugins: {
      legend: {
        position: 'bottom',
        labels: {
          color: 'rgba(255, 255, 255, 0.75)',
          font: {
            size: 11,
            family: 'Inter, sans-serif',
          },
          boxWidth: 12,
          padding: 14,
        },
      },
      tooltip: {
        backgroundColor: 'rgba(18, 22, 36, 0.95)',
        titleColor: '#fff',
        bodyColor: 'rgba(255, 255, 255, 0.8)',
        borderColor: 'rgba(255, 255, 255, 0.15)',
        borderWidth: 1,
        padding: 10,
        callbacks: {
          label: (context) => `${context.dataset.label}: ${context.raw}%`,
        },
      },
    },
  }

  // Market Tags
  const marketTags = [
    { label: 'Kubernetes', tag: 'High Growth (+38%)', color: 'bg-iris/20 text-iris-light border-iris/30' },
    { label: 'Cloud Sec', tag: 'Critical Gap', color: 'bg-coral/20 text-coral border-coral/30' },
    { label: 'Python', tag: 'High Demand', color: 'bg-sky/20 text-sky border-sky/30' },
    { label: 'Java', tag: 'Core Enterprise', color: 'bg-jade/20 text-jade border-jade/30' },
  ]

  return (
    <div className="card p-5 flex flex-col justify-between">
      <div className="flex items-center justify-between mb-2">
        <div>
          <h3 className="font-bold text-base text-white">{title}</h3>
          <p className="text-xs text-ink/60">{subtitle}</p>
        </div>
        <span className="text-[10px] uppercase tracking-wider font-semibold px-2 py-0.5 rounded-full bg-iris/15 text-iris-light border border-iris/20">
          Radar Dynamic
        </span>
      </div>

      <div className="h-[260px] w-full my-1">
        <Radar data={data} options={options} />
      </div>

      <div className="mt-3 pt-3 border-t border-white/5">
        <span className="text-[11px] font-semibold text-ink/60 block mb-1.5">2026 Market Relevance Tags:</span>
        <div className="flex flex-wrap gap-1.5">
          {marketTags.map((mt, i) => (
            <span key={i} className={`text-[10px] font-medium px-2 py-0.5 rounded-full border ${mt.color}`}>
              {mt.label}: {mt.tag}
            </span>
          ))}
        </div>
      </div>
    </div>
  )
}
