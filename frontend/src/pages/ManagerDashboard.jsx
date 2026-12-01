import React, { useMemo, useState, useEffect } from 'react'
import { jsPDF } from 'jspdf'
import api from '../services/api.js'
import TopBar from '../components/TopBar.jsx'
import StatCard from '../components/StatCard.jsx'
import { Target, Flame, Clock, ShieldCheck, Download } from '../components/Icons.jsx'

// ---------------------------------------------------------------------------
// Fallback & theme definitions
// ---------------------------------------------------------------------------

const DEFAULT_SKILLS = ['Java', 'Python', 'K8s', 'Cloud Sec', 'React']

const cellColor = {
  jade: 'bg-jade',
  sky: 'bg-sky',
  amber: 'bg-amber',
  coral: 'bg-coral',
  none: 'bg-panel',
}

// Tiles in the skill grid: translucent tint + coloured hairline, so the text
// stays readable on the dark background. Full class strings for Tailwind.
const cellTile = {
  jade: 'bg-jade/15 border-jade/40',
  sky: 'bg-sky/15 border-sky/40',
  amber: 'bg-amber/15 border-amber/40',
  coral: 'bg-coral/15 border-coral/45',
  none: 'bg-ink/[0.03] border-line border-dashed',
}

const statusFor = (current, target) => {
  if (current >= target) return { label: 'On track', color: 'text-jade' }
  if (target - current <= 15) return { label: 'Needs push', color: 'text-amber' }
  return { label: 'At risk', color: 'text-coral' }
}

const person = (name, current, target) => ({
  name,
  current,
  target,
  ...statusFor(current, target),
})

const cell = (color, current, target, people = []) => ({
  color,
  current,
  target,
  people,
})

// Manager's scope default fallback
const initialOrg = {
  Chennai: {
    Backend: {
      Java: cell('jade', 85, 90, [person('Arjun Mehta', 88, 90), person('Divya Shah', 82, 90)]),
      Python: cell('sky', 74, 88, [person('Priya Nair', 76, 88), person('Vikram Rao', 70, 88)]),
      K8s: cell('amber', 55, 85, [person('Rahul Iyer', 55, 85), person('Sneha Kapoor', 58, 85)]),
      'Cloud Sec': cell('coral', 28, 80, [person('Ravi Kumar', 30, 80), person('Ananya Singh', 25, 80)]),
      React: cell('none', 0, 0, []),
    },
    Platform: {
      Java: cell('none', 0, 0, []),
      Python: cell('amber', 60, 85, [person('Karthik Subramaniam', 60, 85)]),
      K8s: cell('jade', 88, 90, [person('Meera Pillai', 88, 90)]),
      'Cloud Sec': cell('coral', 32, 82, [person('Suresh Babu', 32, 82), person('Lakshmi Menon', 35, 82)]),
      React: cell('none', 0, 0, []),
    },
    Frontend: {
      Java: cell('none', 0, 0, []),
      Python: cell('none', 0, 0, []),
      K8s: cell('none', 0, 0, []),
      'Cloud Sec': cell('amber', 50, 75, [person('Aditi Rao', 50, 75)]),
      React: cell('jade', 90, 90, [person('Nikhil Verma', 90, 90), person('Pooja Desai', 86, 90)]),
    },
    QA: {
      Java: cell('sky', 68, 80, [person('Farhan Sheikh', 68, 80)]),
      Python: cell('none', 0, 0, []),
      K8s: cell('coral', 22, 75, [person('Kavya Reddy', 22, 75)]),
      'Cloud Sec': cell('coral', 20, 70, [person('Rohit Malhotra', 20, 70)]),
      React: cell('none', 0, 0, []),
    },
  },
}

const colorRank = { jade: 0, sky: 1, amber: 2, coral: 3, none: -1 }

function deptSummary(deptSkills) {
  const entries = Object.values(deptSkills).filter((s) => s && s.color !== 'none')
  if (entries.length === 0) return { avgGap: 0, worst: 'none' }
  const avgGap = Math.round(
    entries.reduce((sum, s) => sum + ((s.target || 80) - (s.current || 0)), 0) / entries.length
  )
  const worst = entries.reduce(
    (w, s) => (colorRank[s.color] > colorRank[w] ? s.color : w),
    'jade'
  )
  return { avgGap, worst }
}

const HOURS_PER_POINT = 1.6

const initialGapAnalysis = [
  { skill: 'Cloud Security', current: 34, futureState: 85, headcount: 9, hoursNeeded: 73 },
  { skill: 'Kubernetes', current: 59, futureState: 88, headcount: 6, hoursNeeded: 28 },
  { skill: 'React', current: 84, futureState: 88, headcount: 4, hoursNeeded: 5 },
  { skill: 'Java', current: 76, futureState: 88, headcount: 5, hoursNeeded: 19 },
  { skill: 'Python', current: 74, futureState: 86, headcount: 4, hoursNeeded: 15 },
]

const initialRoadmap = [
  {
    id: 1,
    employee: 'Ravi Kumar',
    skill: 'Cloud Sec',
    current: 30,
    expected: 80,
    deadline: '2026-12-15',
  },
  {
    id: 2,
    employee: 'Dev Chatterjee',
    skill: 'K8s',
    current: 34,
    expected: 82,
    deadline: '2026-11-01',
  },
]

const initialOkrs = [
  {
    id: 1,
    objective: 'Close the Cloud Security skill desert across engineering',
    keyResults: [
      { label: '80% of backend + platform engineers reach L3 Cloud Sec', progress: 42 },
      { label: 'Reduce critical (coral) Cloud Sec cells from 6 to 1', progress: 33 },
    ],
  },
  {
    id: 2,
    objective: 'Get QA and platform teams project-ready on Kubernetes',
    keyResults: [
      { label: 'Average K8s proficiency from 24% to 75%', progress: 20 },
      { label: 'Every engineer completes CKA foundations course', progress: 55 },
    ],
  },
]

const initialValidations = [
  {
    id: 1,
    employee: 'Priya Nair',
    skill: 'Kubernetes',
    rating: '4 / 5',
    evidence: 'CKA cert uploaded',
    status: 'pending',
  },
  {
    id: 2,
    employee: 'Vikram Rao',
    skill: 'Terraform',
    rating: '3 / 5',
    evidence: 'No evidence attached',
    status: 'pending',
  },
]

const TABS = [
  { id: 'heatmap', label: 'Skill Heatmap' },
  { id: 'gap', label: 'Gap Analysis Report' },
  { id: 'validations', label: 'Validations & Approvals' },
]

export default function ManagerDashboard() {
  const [activeTab, setActiveTab] = useState('heatmap')
  const [org, setOrg] = useState(initialOrg)
  const [skillsList, setSkillsList] = useState(DEFAULT_SKILLS)
  const [apiHeatmapRows, setApiHeatmapRows] = useState([])
  const [gapAnalysisData, setGapAnalysisData] = useState(initialGapAnalysis)
  const [projects, setProjects] = useState([])
  const [validations, setValidations] = useState(initialValidations)

  useEffect(() => {
    // 1. GET /api/manager/skill-heatmap
    api.manager
      .skillHeatmap()
      .then((res) => {
        if (res?.success && Array.isArray(res.heatmap) && res.heatmap.length > 0) {
          setApiHeatmapRows(res.heatmap)
          if (Array.isArray(res.skills) && res.skills.length > 0) {
            const skillNames = res.skills.map((s) => s.skill_name || s.name).filter(Boolean)
            if (skillNames.length > 0) setSkillsList(skillNames)
          }
        }
      })
      .catch((err) => console.log('Manager heatmap fallback:', err))

    // 2. GET /api/manager/skill-gaps
    api.manager
      .skillGaps()
      .then((res) => {
        if (res?.success && Array.isArray(res.skill_gaps) && res.skill_gaps.length > 0) {
          const mapped = res.skill_gaps.map((g) => ({
            skill: g.skill_name || `Skill #${g.skill_id}`,
            current: Math.round((g.qualified_people / Math.max(1, g.required_people)) * 100),
            futureState: 100,
            headcount: g.required_people || 5,
            hoursNeeded: (g.people_gap || 1) * 20,
            projectName: g.project_name,
            priority: g.priority,
          }))
          setGapAnalysisData(mapped)
        }
      })
      .catch((err) => console.log('Manager gaps fallback:', err))

    // 3. GET /api/manager/projects
    api.manager
      .projects()
      .then((res) => {
        if (res?.success && Array.isArray(res.projects)) {
          setProjects(res.projects)
        }
      })
      .catch((err) => console.log('Manager projects fallback:', err))
  }, [])

  const decide = (id, status) => {
    // TODO: PATCH /api/skill-validations/:id { status }
    setValidations((prev) => prev.map((v) => (v.id === id ? { ...v, status } : v)))
  }

  const trackedCells = useMemo(() => {
    return Object.values(org).flatMap((depts) =>
      Object.values(depts).flatMap((skills) => Object.values(skills).filter((c) => c && c.color !== 'none'))
    )
  }, [org])

  const overallAvgGap = useMemo(() => {
    if (trackedCells.length === 0) return 18
    return Math.round(
      trackedCells.reduce((sum, c) => sum + ((c.target || 80) - (c.current || 0)), 0) / trackedCells.length
    )
  }, [trackedCells])

  const criticalCells = useMemo(() => {
    return trackedCells.filter((c) => c.color === 'coral').length
  }, [trackedCells])

  const coveragePct = useMemo(() => {
    if (trackedCells.length === 0) return 76
    return Math.round(
      (trackedCells.filter((c) => c.color === 'jade' || c.color === 'sky').length / trackedCells.length) * 100
    )
  }, [trackedCells])

  const totalHours = useMemo(() => {
    return gapAnalysisData.reduce((sum, g) => sum + (g.hoursNeeded || 0), 0)
  }, [gapAnalysisData])

  const locationSummaries = useMemo(
    () =>
      Object.entries(org).map(([loc, depts]) => {
        const deptEntries = Object.values(depts).map((d) => deptSummary(d))
        const worst = deptEntries.reduce(
          (w, d) => (colorRank[d.worst] > colorRank[w] ? d.worst : w),
          'jade'
        )
        const avgGap = Math.round(
          deptEntries.reduce((s, d) => s + d.avgGap, 0) / (deptEntries.length || 1)
        )
        return { loc, worst, avgGap }
      }),
    [org]
  )

  const downloadPdf = () => {
    const doc = new jsPDF()
    let y = 18

    // Header
    doc.setFontSize(18)
    doc.setFont(undefined, 'bold')
    doc.text('SkillSync — Manager Engineering & Gap Report', 14, y)
    doc.setFont(undefined, 'normal')
    doc.setFontSize(9)
    y += 7
    doc.text(`Generated: ${new Date().toLocaleString()}  ·  Scope: Engineering & Department Team`, 14, y)
    y += 10

    // Executive Metrics
    doc.setFontSize(12)
    doc.setFont(undefined, 'bold')
    doc.text('1. Executive Team Competency Metrics', 14, y)
    doc.setFont(undefined, 'normal')
    doc.setFontSize(10)
    y += 7
    doc.text(`• Average Skill Gap: ${overallAvgGap} pts`, 14, y)
    y += 6
    doc.text(`• Critical Gap Cells: ${criticalCells} areas requiring urgent upskilling`, 14, y)
    y += 6
    doc.text(`• Total Training Hours to Bridge Gaps: ${totalHours} hours`, 14, y)
    y += 6
    doc.text(`• Team Project Coverage: ${coveragePct}%`, 14, y)
    y += 10

    // Gap Analysis Section
    doc.setFontSize(12)
    doc.setFont(undefined, 'bold')
    doc.text('2. Project Gap Analysis — Current State vs. Future State', 14, y)
    doc.setFont(undefined, 'normal')
    doc.setFontSize(9)
    y += 7
    gapAnalysisData.forEach((g) => {
      if (y > 270) {
        doc.addPage()
        y = 18
      }
      doc.text(
        `• ${g.skill} ${g.projectName ? `[${g.projectName}]` : ''}: ${g.current}% Current -> ${g.futureState}% Target | Headcount: ${g.headcount} | Training: ${g.hoursNeeded}h needed`,
        14,
        y
      )
      y += 6
    })
    y += 6

    // Location / Department Summaries
    doc.setFontSize(12)
    doc.setFont(undefined, 'bold')
    doc.text('3. Regional Skill Desert & Location Breakdown', 14, y)
    doc.setFont(undefined, 'normal')
    doc.setFontSize(9)
    y += 7
    locationSummaries.forEach((l) => {
      if (y > 270) {
        doc.addPage()
        y = 18
      }
      doc.text(
        `• ${l.loc} Region: Average Skill Gap ${l.avgGap} pts (Worst Category: ${l.worst.toUpperCase()})`,
        14,
        y
      )
      y += 6
    })

    doc.save('skillsync-manager-gap-report.pdf')
  }

  const trends = {
    gap: [41, 40, 42, 39, 38, 37, 36, overallAvgGap],
    hours: [210, 204, 198, 201, 190, 184, 179, totalHours],
  }

  return (
    <section className="min-h-screen">
      <TopBar />
      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="flex items-start sm:items-center justify-between gap-4 flex-wrap mb-8">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold">
              Engineering Team & Skill Governance
            </h1>
            <p className="text-sm text-ink/60 mt-2">
              Scoped to your department and team project requirements.
            </p>
          </div>
          <button
            onClick={downloadPdf}
            className="btn-primary flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-semibold"
          >
            <Download className="w-4 h-4" />
            Download report (PDF)
          </button>
        </div>

        {/* Headline numbers */}
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-6">
          <StatCard
            icon={Target}
            label="Average skill gap"
            value={overallAvgGap}
            suffix="pts"
            note="Across tracked team skills"
            trend={trends.gap}
            tone="amber"
          />
          <StatCard
            icon={Flame}
            label="Critical gaps"
            value={criticalCells}
            note="Skill requirements with high gap"
            tone="coral"
            trend={[4, 5, 5, 6, 6, 7, 7, criticalCells]}
          />
          <StatCard
            icon={Clock}
            label="Training hours to close gaps"
            value={totalHours}
            suffix="h"
            note="Across target skill requirements"
            trend={trends.hours}
            tone="iris"
            highlight
          />
          <StatCard
            icon={ShieldCheck}
            label="Team coverage"
            value={coveragePct}
            suffix="%"
            note="Cells covered or near target"
            ring={coveragePct}
            tone="mint"
          />
        </div>

        {/* Tabs */}
        <div className="flex gap-2 mb-6 flex-wrap">
          {TABS.map((t) => (
            <button
              key={t.id}
              onClick={() => setActiveTab(t.id)}
              className={`px-4 py-2 rounded-xl text-xs font-semibold ${
                activeTab === t.id ? 'chip-on' : 'chip'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        {/* ------------------------------------------------------------- */}
        {/* SKILL HEATMAP (STATIC)                                         */}
        {/* ------------------------------------------------------------- */}
        {activeTab === 'heatmap' && (
          <div className="space-y-6">
            <div className="card p-5 sm:p-6">
              <div className="flex items-start justify-between gap-4 flex-wrap mb-4">
                <div>
                  <h3 className="font-bold text-base mb-1">Skill Heatmap — Team Proficiency Matrix</h3>
                  <p className="text-xs text-ink/60">
                    Static non-drillable overview of team skill proficiency across your department and locations.
                  </p>
                </div>
              </div>

              {/* Heatmap Matrix Table */}
              <div className="overflow-x-auto">
                <table className="w-full text-sm min-w-[700px] border-collapse">
                  <thead>
                    <tr className="text-left text-xs text-ink/50 border-b border-line">
                      <th className="pb-3 pr-4 font-semibold">
                        {apiHeatmapRows.length > 0 ? 'Team Member / Code' : 'Location / Department'}
                      </th>
                      {skillsList.slice(0, 6).map((skill) => (
                        <th key={skill} className="pb-3 px-3 font-semibold text-center">
                          {skill}
                        </th>
                      ))}
                      <th className="pb-3 pl-4 font-semibold text-right">Avg Gap</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-panel">
                    {apiHeatmapRows.length > 0 ? (
                      apiHeatmapRows.map((emp) => {
                        const empSkillMap = {}
                        emp.skills.forEach((s) => {
                          empSkillMap[s.skill_name] = s.level
                        })
                        const avgLvl = Math.round(
                          emp.skills.reduce((sum, s) => sum + (s.level || 0), 0) / (emp.skills.length || 1)
                        )
                        return (
                          <tr key={emp.user_id} className="hover:bg-ink/[0.02]">
                            <td className="py-3.5 pr-4">
                              <div className="flex items-center gap-2">
                                <span className="text-[10px] font-bold px-2 py-0.5 rounded-md bg-ink/10 text-ink/70">
                                  {emp.employee_code || 'EMP'}
                                </span>
                                <span className="font-semibold text-ink">{emp.full_name}</span>
                              </div>
                            </td>
                            {skillsList.slice(0, 6).map((skill) => {
                              const lvl = empSkillMap[skill] || 0
                              const pct = lvl * 20
                              const colorKey = lvl >= 4 ? 'jade' : lvl === 3 ? 'sky' : lvl === 2 ? 'amber' : lvl === 1 ? 'coral' : 'none'
                              return (
                                <td key={skill} className="py-3 px-2 text-center">
                                  {lvl > 0 ? (
                                    <div className={`inline-block w-full max-w-[110px] rounded-xl border p-2 text-left ${cellTile[colorKey]}`}>
                                      <div className="flex items-center justify-between gap-1 mb-1">
                                        <span className="text-[11px] font-bold text-ink">L{lvl} ({pct}%)</span>
                                        <span className="text-[10px] text-ink/50">/ L5</span>
                                      </div>
                                      <div className="h-1 rounded-full bg-black/20">
                                        <div
                                          className={`h-1 rounded-full ${cellColor[colorKey]}`}
                                          style={{ width: `${pct}%` }}
                                        />
                                      </div>
                                    </div>
                                  ) : (
                                    <span className="text-xs text-ink/30">—</span>
                                  )}
                                </td>
                              )
                            })}
                            <td className="py-3.5 pl-4 text-right">
                              <div className="inline-flex items-center gap-1.5">
                                <span className="font-semibold text-xs text-ink">{Math.max(0, (5 - avgLvl) * 15)} pts</span>
                              </div>
                            </td>
                          </tr>
                        )
                      })
                    ) : (
                      Object.entries(org).flatMap(([loc, depts]) =>
                        Object.entries(depts).map(([dept, skills]) => {
                          const { avgGap, worst } = deptSummary(skills)
                          return (
                            <tr key={`${loc}-${dept}`} className="hover:bg-ink/[0.02]">
                              <td className="py-3.5 pr-4">
                                <div className="flex items-center gap-2">
                                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-md bg-ink/10 text-ink/70">
                                    {loc}
                                  </span>
                                  <span className="font-semibold text-ink">{dept}</span>
                                </div>
                              </td>
                              {skillsList.slice(0, 5).map((skill) => {
                                const c = skills[skill]
                                const tracked = c && c.color !== 'none'
                                return (
                                  <td key={skill} className="py-3 px-2 text-center">
                                    {tracked ? (
                                      <div className={`inline-block w-full max-w-[120px] rounded-xl border p-2 text-left ${cellTile[c.color]}`}>
                                        <div className="flex items-center justify-between gap-1 mb-1">
                                          <span className="text-[11px] font-bold text-ink">{c.current}%</span>
                                          <span className="text-[10px] text-ink/50">/ {c.target}%</span>
                                        </div>
                                        <div className="h-1 rounded-full bg-black/20">
                                          <div
                                            className={`h-1 rounded-full ${cellColor[c.color]}`}
                                            style={{ width: `${Math.min(100, (c.current / c.target) * 100)}%` }}
                                          />
                                        </div>
                                      </div>
                                    ) : (
                                      <span className="text-xs text-ink/30">—</span>
                                    )}
                                  </td>
                                )
                              })}
                              <td className="py-3.5 pl-4 text-right">
                                <div className="inline-flex items-center gap-1.5">
                                  <span className={`w-2 h-2 rounded-full ${cellColor[worst]}`} />
                                  <span className="font-semibold text-xs text-ink">{avgGap} pts</span>
                                </div>
                              </td>
                            </tr>
                          )
                        })
                      )
                    )}
                  </tbody>
                </table>
              </div>

              {/* Legend */}
              <div className="flex items-center gap-5 text-[11px] mt-6 pt-4 border-t border-line text-ink/60 flex-wrap">
                <span className="font-semibold text-ink/80 mr-1">Status:</span>
                <span className="flex items-center gap-1.5">
                  <span className="w-2.5 h-2.5 rounded-sm bg-jade inline-block shadow-mint" /> Covered / Expert (&ge; L4)
                </span>
                <span className="flex items-center gap-1.5">
                  <span className="w-2.5 h-2.5 rounded-sm bg-sky inline-block" /> Competent (L3)
                </span>
                <span className="flex items-center gap-1.5">
                  <span className="w-2.5 h-2.5 rounded-sm bg-amber inline-block" /> Intermediate (L2)
                </span>
                <span className="flex items-center gap-1.5">
                  <span className="w-2.5 h-2.5 rounded-sm bg-coral inline-block" /> Critical Gap (L1)
                </span>
              </div>
            </div>

            {/* Location / Department Summary Cards */}
            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {locationSummaries.map(({ loc, worst, avgGap }) => (
                <div key={loc} className="card p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-bold text-sm">{loc} Region</span>
                    <span className={`w-2.5 h-2.5 rounded-full ${cellColor[worst]}`} />
                  </div>
                  <p className="text-xs text-ink/60">
                    Average gap: <span className="font-semibold text-ink">{avgGap} pts</span>
                  </p>
                  <p className="text-[11px] text-ink/50 mt-1">
                    {Object.keys(org[loc] || {}).length || 1} departments tracked
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* ------------------------------------------------------------- */}
        {/* GAP ANALYSIS REPORT                                            */}
        {/* ------------------------------------------------------------- */}
        {activeTab === 'gap' && (
          <div className="space-y-6">
            <div className="card p-5 sm:p-6">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4">
                <div>
                  <h3 className="font-bold text-base text-white">Gap Analysis — Current State vs. Future Project State</h3>
                  <p className="text-xs text-ink/60">
                    Calculates required training hours to bridge technical gaps across team project commitments.
                  </p>
                </div>
                <span className="text-[10px] uppercase font-bold tracking-wider px-2.5 py-1 rounded-full bg-iris/15 text-iris-light border border-iris/25 w-fit">
                  Project Readiness Engine
                </span>
              </div>

              <div className="space-y-5 pt-2">
                {gapAnalysisData.map((g, idx) => (
                  <div key={idx} className="bg-white/[0.02] border border-white/10 rounded-2xl p-4">
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-2">
                      <div className="flex items-center gap-2.5">
                        <span className="font-bold text-sm text-white">{g.skill}</span>
                        {g.projectName && (
                          <span className="text-[10px] font-semibold bg-white/10 px-2 py-0.5 rounded-full text-ink/70">
                            {g.projectName}
                          </span>
                        )}
                        {g.priority && (
                          <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                            g.priority === 'HIGH' || g.priority === 'CRITICAL' ? 'bg-coral/20 text-coral' : 'bg-amber/20 text-amber'
                          }`}>
                            {g.priority} Priority
                          </span>
                        )}
                      </div>
                      <div className="flex items-center gap-3 text-xs">
                        <span className="text-ink/60">Headcount: <strong className="text-white">{g.headcount} engineers</strong></span>
                        <span className="font-bold text-iris-light bg-iris/15 px-2.5 py-1 rounded-lg border border-iris/20">
                          ⏱ {g.hoursNeeded}h needed to bridge
                        </span>
                      </div>
                    </div>

                    <div className="relative w-full h-3 bg-white/10 rounded-full overflow-hidden my-2">
                      <div
                        className={`h-full rounded-full transition-all duration-500 ${
                          g.current >= 75 ? 'bg-jade' : g.current >= 45 ? 'bg-sky' : 'bg-coral'
                        }`}
                        style={{ width: `${g.current}%` }}
                      />
                    </div>

                    <div className="flex justify-between text-[11px] text-ink/60 mt-1">
                      <span>Current State: <strong className="text-white">{g.current}%</strong> Readiness</span>
                      <span>Future Target: <strong className="text-jade">{g.futureState}%</strong> Required</span>
                    </div>
                  </div>
                ))}
              </div>

              <div className="mt-6 pt-4 border-t border-white/10 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
                <div>
                  <p className="text-xs text-ink/60">Total training hours required across all project gaps</p>
                  <p className="text-2xl font-extrabold text-white">
                    {totalHours}
                    <span className="text-sm font-semibold text-iris-light ml-1">hours</span>
                  </p>
                </div>
                <p className="text-xs text-ink/50 max-w-sm text-left sm:text-right">
                  Training hours are computed via verified course curricula and 1-on-1 faculty mentoring sessions.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* ------------------------------------------------------------- */}
        {/* VALIDATIONS                                                    */}
        {/* ------------------------------------------------------------- */}
        {activeTab === 'validations' && (
          <div className="card p-5 sm:p-6">
            <h3 className="font-bold text-base mb-4">Skills pending your validation</h3>
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs text-ink/50 border-b border-line">
                  <th className="pb-2 font-semibold">Employee</th>
                  <th className="pb-2 font-semibold">Skill claimed</th>
                  <th className="pb-2 font-semibold">Self-rating</th>
                  <th className="pb-2 font-semibold">Evidence</th>
                  <th className="pb-2 font-semibold" />
                </tr>
              </thead>
              <tbody className="divide-y divide-panel">
                {validations.map((v) => (
                  <tr key={v.id}>
                    <td className="py-3 font-semibold">{v.employee}</td>
                    <td className="py-3">{v.skill}</td>
                    <td className="py-3">{v.rating}</td>
                    <td className="py-3 text-ink/70">{v.evidence}</td>
                    <td className="py-3 text-right space-x-2">
                      {v.status === 'pending' ? (
                        <>
                          <button
                            onClick={() => decide(v.id, 'approved')}
                            className="btn-primary text-xs font-semibold px-3.5 py-1.5 rounded-lg"
                          >
                            Approve
                          </button>
                          <button
                            onClick={() => decide(v.id, 'rejected')}
                            className="border border-line bg-ink/5 hover:border-coral/60 hover:text-coral transition text-xs font-semibold px-3.5 py-1.5 rounded-lg"
                          >
                            Reject
                          </button>
                        </>
                      ) : (
                        <span
                          className={`text-xs font-semibold ${
                            v.status === 'approved' ? 'text-jade' : 'text-coral'
                          }`}
                        >
                          {v.status === 'approved' ? 'Approved' : 'Rejected'}
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </section>
  )
}
