import React, { useMemo, useState, useEffect } from 'react'
import { jsPDF } from 'jspdf'
import api from '../services/api.js'
import TopBar from '../components/TopBar.jsx'
import StatCard from '../components/StatCard.jsx'
import { Users, Award, Layers, Zap, Plus, Search } from '../components/Icons.jsx'

// ---------------------------------------------------------------------------
// Fallback defaults
// ---------------------------------------------------------------------------

const SKILL_CATEGORIES = ['Backend', 'Frontend', 'Cloud & DevOps', 'Data', 'Security', 'Soft Skills']

const initialCourses = [
  { id: 1, title: 'Kubernetes for Platform Engineers', category: 'Cloud & DevOps', duration: '6h', enrolled: 84 },
  { id: 2, title: 'Advanced React Patterns', category: 'Frontend', duration: '4h', enrolled: 132 },
  { id: 3, title: 'Cloud Security Fundamentals', category: 'Security', duration: '5h', enrolled: 41 },
  { id: 4, title: 'Java Concurrency Deep Dive', category: 'Backend', duration: '8h', enrolled: 67 },
  { id: 5, title: 'SQL & Data Modeling', category: 'Data', duration: '3h', enrolled: 98 },
  { id: 6, title: 'Giving Effective Feedback', category: 'Soft Skills', duration: '2h', enrolled: 156 },
]

const SKILL_LIST = ['Java', 'Python', 'K8s', 'Cloud Sec', 'React', 'SQL']

const mkSkills = (levels) =>
  SKILL_LIST.map((name, i) => ({ name, level: levels[i] ?? 1 }))

const initialUsers = [
  {
    id: 1,
    name: 'Priya Nair',
    email: 'priya.nair@bnpparibas.com',
    dept: 'Backend',
    location: 'Chennai',
    skills: mkSkills([3, 4, 4, 2, 1, 3]),
  },
  {
    id: 2,
    name: 'Vikram Rao',
    email: 'vikram.rao@bnpparibas.com',
    dept: 'Backend',
    location: 'Chennai',
    skills: mkSkills([4, 3, 2, 1, 1, 3]),
  },
  {
    id: 3,
    name: 'Ravi Kumar',
    email: 'ravi.kumar@bnpparibas.com',
    dept: 'Backend',
    location: 'Chennai',
    skills: mkSkills([2, 1, 2, 1, 1, 2]),
  },
  {
    id: 4,
    name: 'Meera Pillai',
    email: 'meera.pillai@bnpparibas.com',
    dept: 'Platform',
    location: 'Chennai',
    skills: mkSkills([3, 3, 5, 2, 1, 2]),
  },
  {
    id: 5,
    name: 'Aisha Khan',
    email: 'aisha.khan@bnpparibas.com',
    dept: 'Backend',
    location: 'Mumbai',
    skills: mkSkills([3, 4, 2, 3, 1, 4]),
  },
]

const activityLog = [
  { id: 1, actor: 'admin@bnpparibas.com', action: 'System health check completed', time: 'Just now' },
  { id: 2, actor: 'admin@bnpparibas.com', action: 'Synchronized skill taxonomy', time: 'Today' },
]

const levelColor = { 1: 'bg-coral', 2: 'bg-amber', 3: 'bg-sky', 4: 'bg-sky', 5: 'bg-jade' }

const trends = {
  employees: [4, 4, 5, 5, 6, 6, 7, 7],
  smes: [1, 1, 2, 2, 2, 3, 3, 3],
  courses: [3, 3, 4, 4, 5, 5, 6, 6],
}

const TABS = [
  { id: 'overview', label: 'Overview' },
  { id: 'courses', label: 'Course Catalog' },
  { id: 'users', label: 'User Skill Governance' },
  { id: 'reports', label: 'Reporting & Export' },
]

export default function AdminDashboard() {
  const [activeTab, setActiveTab] = useState('overview')

  // ---- Course catalog state -------------------------------------------
  const [courses, setCourses] = useState(initialCourses)
  const [showCourseModal, setShowCourseModal] = useState(false)
  const [courseForm, setCourseForm] = useState({ title: '', category: SKILL_CATEGORIES[0], duration: '' })
  const [courseDeleteTarget, setCourseDeleteTarget] = useState(null)

  // ---- User governance state -------------------------------------------
  const [users, setUsers] = useState(initialUsers)
  const [userSearch, setUserSearch] = useState('')
  const [selectedUserId, setSelectedUserId] = useState(initialUsers[0]?.id || 1)
  const [savedFlash, setSavedFlash] = useState(false)
  const [backendStats, setBackendStats] = useState(null)

  const loadAdminData = () => {
    // 1. Dashboard metrics
    api.admin
      .dashboard()
      .then((res) => {
        if (res?.success && res.dashboard) {
          setBackendStats(res.dashboard)
        }
      })
      .catch((err) => console.log('Admin dashboard metrics fallback:', err))

    // 2. Courses
    api.admin
      .courses()
      .then((res) => {
        const list = res?.courses || res
        if (Array.isArray(list) && list.length > 0) {
          const mapped = list.map((c) => ({
            id: c.course_id || c.id,
            title: c.course_name || c.title,
            category: c.category || 'Engineering',
            duration: c.duration_hours ? `${c.duration_hours}h` : c.duration || '4h',
            enrolled: c.enrolled_count || 12,
          }))
          setCourses(mapped)
        }
      })
      .catch((err) => console.log('Admin courses fallback:', err))

    // 3. Employees
    api.admin
      .employees()
      .then((res) => {
        const list = res?.employees || res
        if (Array.isArray(list) && list.length > 0) {
          const mappedUsers = list.map((u) => ({
            id: u.user_id || u.id,
            name: u.full_name || u.name,
            email: u.email,
            dept: u.department_name || u.dept || 'Engineering',
            location: u.location_name || u.location || 'Chennai',
            skills: Array.isArray(u.skills) && u.skills.length > 0
              ? u.skills.map((s) => ({
                  id: s.skill_id,
                  name: s.skill_name || s.name,
                  level: s.validated_level || s.self_level || s.level || 1,
                }))
              : mkSkills([3, 3, 2, 2, 1, 3]),
          }))
          setUsers(mappedUsers)
          if (mappedUsers.length > 0) setSelectedUserId(mappedUsers[0].id)
        }
      })
      .catch((err) => console.log('Admin employees fallback:', err))
  }

  useEffect(() => {
    loadAdminData()
  }, [])

  const addCourse = async (e) => {
    e.preventDefault()
    if (!courseForm.title.trim() || !courseForm.duration.trim()) return

    const hours = parseInt(courseForm.duration, 10) || 4
    try {
      await api.admin.createCourse({
        course_name: courseForm.title,
        description: `${courseForm.category} training module.`,
        duration_hours: hours,
        category: courseForm.category,
      })
      loadAdminData()
    } catch (err) {
      console.log('Create course API fallback:', err)
      setCourses((prev) => [
        ...prev,
        { id: Date.now(), enrolled: 0, ...courseForm },
      ])
    }
    setCourseForm({ title: '', category: SKILL_CATEGORIES[0], duration: '' })
    setShowCourseModal(false)
  }

  const deleteCourse = async (id) => {
    try {
      if (typeof id === 'number') {
        await api.admin.deleteCourse(id)
      }
    } catch (err) {
      console.log('Delete course API fallback:', err)
    }
    setCourses((prev) => prev.filter((c) => c.id !== id))
    setCourseDeleteTarget(null)
  }

  const overrideSkill = async (userId, skillName, level) => {
    setUsers((prev) =>
      prev.map((u) =>
        u.id !== userId
          ? u
          : { ...u, skills: u.skills.map((s) => (s.name === skillName ? { ...s, level } : s)) }
      )
    )

    try {
      const u = users.find((x) => x.id === userId)
      const targetSkill = u?.skills?.find((s) => s.name === skillName)
      if (targetSkill?.id) {
        await api.admin.updateEmployeeSkills(userId, {
          skills: [{ skill_id: targetSkill.id, validated_level: level }],
        })
      }
    } catch (err) {
      console.log('Update skill API fallback:', err)
    }

    setSavedFlash(true)
    setTimeout(() => setSavedFlash(false), 1500)
  }

  // ---- Global metrics (derived) -----------------------------------------
  const metrics = useMemo(() => {
    const activeEmployees = users.length
    const activeSMEs = Math.max(1, Math.round(users.length * 0.4))
    const totalCourses = courses.length
    const avgSkillLevel =
      users.reduce((sum, u) => sum + u.skills.reduce((s, sk) => s + sk.level, 0) / u.skills.length, 0) /
      users.length
    const healthScore = Math.round((avgSkillLevel / 5) * 100)
    return { activeEmployees, activeSMEs, totalCourses, healthScore }
  }, [users, courses])

  const healthColor =
    metrics.healthScore >= 75 ? 'text-jade' : metrics.healthScore >= 50 ? 'text-amber' : 'text-coral'

  // ---- Report export (mock) ----------------------------------------------
  const downloadPdfReport = (reportName, lines) => {
    const doc = new jsPDF()
    let y = 18
    doc.setFontSize(16)
    doc.setFont(undefined, 'bold')
    doc.text(`SkillSync — ${reportName}`, 14, y)
    doc.setFont(undefined, 'normal')
    doc.setFontSize(10)
    y += 7
    doc.text(`Generated ${new Date().toLocaleString()}`, 14, y)
    y += 10
    doc.setFontSize(11)
    lines.forEach((line) => {
      if (y > 280) {
        doc.addPage()
        y = 18
      }
      doc.text(line, 14, y)
      y += 7
    })
    doc.save(`${reportName.toLowerCase().replace(/\s+/g, '-')}.pdf`)
  }

  const downloadCsv = (filename, headers, rows) => {
    // Exported as CSV, which Excel opens natively — swap for a true .xlsx
    // (e.g. via SheetJS) server-side if a binary workbook is required.
    const csv = [headers.join(','), ...rows.map((r) => r.map((v) => `"${v}"`).join(','))].join('\n')
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    a.click()
    URL.revokeObjectURL(url)
  }

  const exportGrowthReport = (format) => {
    const lines = users.map(
      (u) => `${u.name} (${u.dept}, ${u.location}): avg skill level ${(
        u.skills.reduce((s, sk) => s + sk.level, 0) / u.skills.length
      ).toFixed(1)} / 5`
    )
    if (format === 'pdf') downloadPdfReport('Org-wide Skill Growth Report', lines)
    else
      downloadCsv(
        'skill-growth-report.csv',
        ['Employee', 'Department', 'Location', ...SKILL_LIST],
        users.map((u) => [u.name, u.dept, u.location, ...u.skills.map((s) => s.level)])
      )
  }

  const exportBottleneckReport = (format) => {
    const bottlenecks = SKILL_LIST.map((skill) => {
      const avg =
        users.reduce((s, u) => s + (u.skills.find((sk) => sk.name === skill)?.level || 0), 0) / users.length
      return { skill, avg: Number(avg.toFixed(2)) }
    }).sort((a, b) => a.avg - b.avg)
    if (format === 'pdf')
      downloadPdfReport(
        'Skill Bottleneck Analysis',
        bottlenecks.map((b) => `${b.skill}: avg proficiency ${b.avg} / 5 across ${users.length} employees`)
      )
    else downloadCsv('bottleneck-analysis.csv', ['Skill', 'Avg proficiency (of 5)'], bottlenecks.map((b) => [b.skill, b.avg]))
  }

  const exportAuditLog = (format) => {
    if (format === 'pdf')
      downloadPdfReport('Audit Log', activityLog.map((a) => `[${a.time}] ${a.actor} — ${a.action}`))
    else
      downloadCsv(
        'audit-log.csv',
        ['Timestamp', 'Actor', 'Action'],
        activityLog.map((a) => [a.time, a.actor, a.action])
      )
  }

  return (
    <section className="min-h-screen">
      <TopBar />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8">
        <div className="mb-8">
          <h1 className="text-2xl sm:text-3xl font-bold">Global administration</h1>
          <p className="text-sm text-ink/60 mt-2">
            Full org visibility — course catalog, skill governance and reporting.
          </p>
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
        {/* METRICS + OVERVIEW                                             */}
        {/* ------------------------------------------------------------- */}
        {activeTab === 'overview' && (
          <>
            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-6">
              <StatCard
                icon={Users}
                label="Active employees"
                value={metrics.activeEmployees}
                note="With a skill profile"
                trend={trends.employees}
                tone="mint"
              />
              <StatCard
                icon={Award}
                label="Active SMEs"
                value={metrics.activeSMEs}
                note="Available to mentor"
                trend={trends.smes}
                tone="iris"
                highlight
              />
              <StatCard
                icon={Layers}
                label="Cataloged courses"
                value={metrics.totalCourses}
                note="Across six skill categories"
                trend={trends.courses}
                tone="sky"
              />
              <StatCard
                icon={Zap}
                label="Skill gap health score"
                value={metrics.healthScore}
                suffix="%"
                note="Average level vs. level 5"
                ring={metrics.healthScore}
                tone={metrics.healthScore >= 75 ? 'mint' : metrics.healthScore >= 50 ? 'amber' : 'coral'}
                valueClass={healthColor}
              />
            </div>

            <div className="grid lg:grid-cols-2 gap-5">
              <div className="card p-5 sm:p-6">
                <h3 className="font-bold text-base mb-4">Recent admin activity</h3>
                <div className="space-y-3">
                  {activityLog.map((a) => (
                    <div key={a.id} className="flex justify-between text-xs border-b border-panel pb-2 last:border-0">
                      <span className="text-ink/80">{a.action}</span>
                      <span className="text-ink/50 whitespace-nowrap ml-3">{a.time}</span>
                    </div>
                  ))}
                </div>
              </div>
              <div className="card p-5 sm:p-6">
                <h3 className="font-bold text-base mb-4">Quick actions</h3>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <button
                    onClick={() => {
                      setActiveTab('courses')
                      setShowCourseModal(true)
                    }}
                    className="border border-line rounded-xl px-4 py-3.5 text-xs font-semibold text-left hover:border-iris/70 transition bg-ink/5"
                  >
                    + Add new course
                  </button>
                  <button
                    onClick={() => setActiveTab('users')}
                    className="border border-line rounded-xl px-4 py-3.5 text-xs font-semibold text-left hover:border-iris/70 transition bg-ink/5"
                  >
                    Edit a user's skills
                  </button>
                  <button
                    onClick={() => setActiveTab('reports')}
                    className="border border-line rounded-xl px-4 py-3.5 text-xs font-semibold text-left hover:border-iris/70 transition bg-ink/5 sm:col-span-2"
                  >
                    Download org-wide reports
                  </button>
                </div>
              </div>
            </div>
          </>
        )}

        {/* ------------------------------------------------------------- */}
        {/* COURSE CATALOG                                                 */}
        {/* ------------------------------------------------------------- */}
        {activeTab === 'courses' && (
          <div className="card p-5 sm:p-6">
            <div className="flex items-center justify-between mb-4 flex-wrap gap-3">
              <div>
                <h3 className="font-bold text-base">Course catalog</h3>
                <p className="text-xs text-ink/60">{courses.length} courses cataloged</p>
              </div>
              <button
                onClick={() => setShowCourseModal(true)}
                className="btn-primary flex items-center gap-1.5 text-xs font-semibold px-4 py-2.5 rounded-xl"
              >
                <Plus className="w-4 h-4" />
                Add new course
              </button>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-sm min-w-[600px]">
                <thead>
                  <tr className="text-left text-xs text-ink/50 border-b border-line">
                    <th className="pb-2 font-semibold">Title</th>
                    <th className="pb-2 font-semibold">Skill category</th>
                    <th className="pb-2 font-semibold">Duration</th>
                    <th className="pb-2 font-semibold">Enrolled</th>
                    <th className="pb-2 font-semibold" />
                  </tr>
                </thead>
                <tbody className="divide-y divide-panel">
                  {courses.map((c) => (
                    <tr key={c.id}>
                      <td className="py-3 font-semibold">{c.title}</td>
                      <td className="py-3">
                        <span className="text-[10px] font-semibold px-2 py-1 rounded-full bg-ink/10 text-ink/80">
                          {c.category}
                        </span>
                      </td>
                      <td className="py-3 text-ink/70">{c.duration}</td>
                      <td className="py-3 text-ink/70">{c.enrolled}</td>
                      <td className="py-3 text-right">
                        <button
                          onClick={() => setCourseDeleteTarget(c)}
                          className="border border-line bg-ink/5 text-xs font-semibold px-3 py-1.5 rounded-lg text-coral hover:border-coral/70 transition"
                        >
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                  {courses.length === 0 && (
                    <tr>
                      <td colSpan={5} className="py-8 text-center text-xs text-ink/50">
                        No courses in the catalog yet.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* ------------------------------------------------------------- */}
        {/* USER SKILL GOVERNANCE                                          */}
        {/* ------------------------------------------------------------- */}
        {activeTab === 'users' && (
          <div className="grid lg:grid-cols-5 gap-5">
            <div className="card p-5 sm:p-6 lg:col-span-2">
              <h3 className="font-bold text-sm mb-3">Employee directory</h3>
              <div className="relative mb-3">
                <Search className="w-4 h-4 text-ink/50 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  value={userSearch}
                  onChange={(e) => setUserSearch(e.target.value)}
                  placeholder="Search by name, email or department…"
                  className="w-full border border-line rounded-xl pl-9 pr-3 py-2.5 text-sm outline-none focus:border-iris"
                />
              </div>
              <div className="max-h-[520px] overflow-y-auto divide-y divide-panel">
                {filteredUsers.map((u) => (
                  <button
                    key={u.id}
                    onClick={() => setSelectedUserId(u.id)}
                    className={`w-full text-left py-3 px-3 rounded-xl transition ${
                      selectedUserId === u.id ? 'bg-iris/20 ring-1 ring-iris/40' : 'hover:bg-ink/5'
                    }`}
                  >
                    <p className="text-sm font-semibold">{u.name}</p>
                    <p className="text-xs text-ink/60">
                      {u.dept} · {u.location}
                    </p>
                  </button>
                ))}
                {filteredUsers.length === 0 && (
                  <p className="text-xs text-ink/50 py-6 text-center">No employees match "{userSearch}".</p>
                )}
              </div>
            </div>

            <div className="card p-5 sm:p-6 lg:col-span-3">
              {selectedUser ? (
                <>
                  <div className="flex items-center justify-between mb-1">
                    <div>
                      <h3 className="font-bold text-lg">{selectedUser.name}</h3>
                      <p className="text-xs text-ink/60">
                        {selectedUser.email} · {selectedUser.dept}, {selectedUser.location}
                      </p>
                    </div>
                    {savedFlash && (
                      <span className="text-[11px] font-semibold text-jade bg-jade/15 border border-jade/30 px-2.5 py-1 rounded-full">
                        Saved
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-ink/50 mb-5">
                    Overriding a level here replaces the employee's self-assessment and is logged to
                    the audit trail.
                  </p>

                  <div className="space-y-4">
                    {selectedUser.skills.map((s) => (
                      <div key={s.name} className="flex items-center gap-4">
                        <span className="w-24 text-sm font-semibold shrink-0">{s.name}</span>
                        <div className="flex-1 flex items-center gap-1.5">
                          {[1, 2, 3, 4, 5].map((lvl) => (
                            <button
                              key={lvl}
                              onClick={() => overrideSkill(selectedUser.id, s.name, lvl)}
                              title={`Set ${s.name} to level ${lvl}`}
                              className={`h-2.5 flex-1 rounded-full transition ${
                                lvl <= s.level ? levelColor[s.level] : 'bg-ink/10'
                              } ${lvl <= s.level ? '' : 'hover:bg-ink/15'}`}
                            />
                          ))}
                        </div>
                        <span className="w-16 text-right text-xs font-semibold text-ink/70 shrink-0">
                          {s.level} / 5
                        </span>
                      </div>
                    ))}
                  </div>
                </>
              ) : (
                <p className="text-xs text-ink/50">Select an employee to view their skill matrix.</p>
              )}
            </div>
          </div>
        )}

        {/* ------------------------------------------------------------- */}
        {/* REPORTING & EXPORT HUB                                         */}
        {/* ------------------------------------------------------------- */}
        {activeTab === 'reports' && (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
            <div className="card p-5 sm:p-6 flex flex-col">
              <h3 className="font-bold text-sm mb-1">Org-wide skill growth</h3>
              <p className="text-xs text-ink/60 mb-4 flex-1">
                Per-employee proficiency across all tracked skills, for tracking growth over time.
              </p>
              <div className="flex gap-2">
                <button
                  onClick={() => exportGrowthReport('pdf')}
                  className="flex-1 border border-line rounded-xl px-3 py-2.5 text-xs font-semibold hover:border-iris/70 transition bg-ink/5"
                >
                  PDF
                </button>
                <button
                  onClick={() => exportGrowthReport('excel')}
                  className="flex-1 border border-line rounded-xl px-3 py-2.5 text-xs font-semibold hover:border-iris/70 transition bg-ink/5"
                >
                  Excel
                </button>
              </div>
            </div>

            <div className="card p-5 sm:p-6 flex flex-col">
              <h3 className="font-bold text-sm mb-1">Bottleneck analysis</h3>
              <p className="text-xs text-ink/60 mb-4 flex-1">
                Skills with the lowest org-wide average proficiency — the deserts to prioritize
                training for.
              </p>
              <div className="flex gap-2">
                <button
                  onClick={() => exportBottleneckReport('pdf')}
                  className="flex-1 border border-line rounded-xl px-3 py-2.5 text-xs font-semibold hover:border-iris/70 transition bg-ink/5"
                >
                  PDF
                </button>
                <button
                  onClick={() => exportBottleneckReport('excel')}
                  className="flex-1 border border-line rounded-xl px-3 py-2.5 text-xs font-semibold hover:border-iris/70 transition bg-ink/5"
                >
                  Excel
                </button>
              </div>
            </div>

            <div className="card p-5 sm:p-6 flex flex-col">
              <h3 className="font-bold text-sm mb-1">Audit log</h3>
              <p className="text-xs text-ink/60 mb-4 flex-1">
                Every admin override and catalog change, with actor and timestamp, for compliance
                review.
              </p>
              <div className="flex gap-2">
                <button
                  onClick={() => exportAuditLog('pdf')}
                  className="flex-1 border border-line rounded-xl px-3 py-2.5 text-xs font-semibold hover:border-iris/70 transition bg-ink/5"
                >
                  PDF
                </button>
                <button
                  onClick={() => exportAuditLog('excel')}
                  className="flex-1 border border-line rounded-xl px-3 py-2.5 text-xs font-semibold hover:border-iris/70 transition bg-ink/5"
                >
                  Excel
                </button>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* ------------------------------------------------------------- */}
      {/* ADD COURSE MODAL                                                */}
      {/* ------------------------------------------------------------- */}
      {showCourseModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center px-4 z-50">
          <div className="bg-modal border border-line rounded-2xl p-6 shadow-[0_30px_80px_-20px_rgba(23,19,53,0.28)] w-full max-w-md">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-bold text-sm">Add new course</h3>
              <button
                onClick={() => setShowCourseModal(false)}
                className="text-ink/50 hover:text-ink text-lg leading-none"
              >
                ×
              </button>
            </div>
            <form onSubmit={addCourse} className="space-y-3">
              <div>
                <label className="text-xs font-semibold text-ink/70 mb-1 block">Course title</label>
                <input
                  value={courseForm.title}
                  onChange={(e) => setCourseForm((f) => ({ ...f, title: e.target.value }))}
                  className="w-full border border-line rounded-lg px-3 py-2.5 text-sm outline-none focus:border-iris"
                  placeholder="e.g. Terraform for Platform Teams"
                  autoFocus
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-ink/70 mb-1 block">Skill category</label>
                <select
                  value={courseForm.category}
                  onChange={(e) => setCourseForm((f) => ({ ...f, category: e.target.value }))}
                  className="w-full border border-line rounded-lg px-3 py-2.5 text-sm outline-none focus:border-iris bg-ink/5"
                >
                  {SKILL_CATEGORIES.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="text-xs font-semibold text-ink/70 mb-1 block">Duration</label>
                <input
                  value={courseForm.duration}
                  onChange={(e) => setCourseForm((f) => ({ ...f, duration: e.target.value }))}
                  className="w-full border border-line rounded-lg px-3 py-2.5 text-sm outline-none focus:border-iris"
                  placeholder="e.g. 4h"
                />
              </div>
              <div className="flex gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowCourseModal(false)}
                  className="flex-1 border border-line rounded-lg px-3 py-2.5 text-xs font-semibold hover:border-iris/70 transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary flex-1 rounded-xl px-3 py-2.5 text-xs font-semibold"
                >
                  Add course
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ------------------------------------------------------------- */}
      {/* DELETE COURSE CONFIRM                                          */}
      {/* ------------------------------------------------------------- */}
      {courseDeleteTarget && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center px-4 z-50">
          <div className="bg-modal border border-line rounded-2xl p-6 shadow-[0_30px_80px_-20px_rgba(23,19,53,0.28)] w-full max-w-sm">
            <h3 className="font-bold text-sm mb-2">Delete course?</h3>
            <p className="text-xs text-ink/70 mb-5">
              This removes "<span className="font-semibold">{courseDeleteTarget.title}</span>" from the
              catalog. This can't be undone.
            </p>
            <div className="flex gap-2">
              <button
                onClick={() => setCourseDeleteTarget(null)}
                className="flex-1 border border-line rounded-lg px-3 py-2.5 text-xs font-semibold hover:border-iris/70 transition"
              >
                Cancel
              </button>
              <button
                onClick={() => deleteCourse(courseDeleteTarget.id)}
                className="flex-1 bg-coral text-sand rounded-xl px-3 py-2.5 text-xs font-bold hover:brightness-110 transition"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </section>
  )
}
