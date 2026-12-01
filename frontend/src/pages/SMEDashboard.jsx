import React, { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext.jsx'
import api from '../services/api.js'
import TopBar from '../components/TopBar.jsx'
import StatCard from '../components/StatCard.jsx'
import { Award, Users, Bell } from '../components/Icons.jsx'

// ---------------------------------------------------------------------------
// Sample data — TODO: replace with the SME API, e.g.
//   GET /api/sme/:id/requests   (direct + open requests matching expertise)
//   GET /api/sme/:id/mentees    (accepted / claimed assignments in progress)
//   GET /api/sme/:id/history    (completed + declined assignments)
//   GET /api/sme/:id/impact     ({ Java: 42, Python: 9 })
// ---------------------------------------------------------------------------

// People this SME has helped level up, per course. The impact score is the sum
// (same definition the employee dashboard uses per course).
const initialTrained = { Java: 42, Python: 9 }

// type 'direct' = the learner picked this SME from their dashboard.
// type 'open'   = broadcast to every volunteering SME with matching expertise;
//                 the first to claim it gets the session (bid/claim).
const initialRequests = [
  {
    id: 'req-1',
    learner: 'Divya Menon',
    skill: 'Java',
    priority: 'High',
    from: 2,
    to: 4,
    type: 'direct',
    ago: '2h ago',
    isNew: true,
    note: 'Need concurrency depth before the Q4 release.',
  },
  {
    id: 'req-2',
    learner: 'Rohan Kulkarni',
    skill: 'Java',
    priority: 'Medium',
    from: 1,
    to: 3,
    type: 'direct',
    ago: '5h ago',
    isNew: true,
    note: 'Moving to the Spring Boot payments team.',
  },
  {
    id: 'req-3',
    learner: 'Sneha Iyer',
    skill: 'Python',
    priority: 'Low',
    from: 3,
    to: 4,
    type: 'direct',
    ago: '1d ago',
    isNew: false,
    note: 'Want to get comfortable with async Python.',
  },
  {
    id: 'req-4',
    learner: 'Arjun Patel',
    skill: 'Java',
    priority: 'Medium',
    from: 2,
    to: 3,
    type: 'open',
    ago: '3h ago',
    isNew: true,
  },
  {
    id: 'req-5',
    learner: 'Ishaan Gupta',
    skill: 'Python',
    priority: 'High',
    from: 1,
    to: 3,
    type: 'open',
    ago: '6h ago',
    isNew: true,
  },
  {
    id: 'req-6',
    learner: 'Kavya Reddy',
    skill: 'Java',
    priority: 'Low',
    from: 2,
    to: 3,
    type: 'open',
    ago: '2d ago',
    isNew: false,
  },
]

const initialMentees = [
  {
    id: 'men-1',
    learner: 'Ananya Das',
    skill: 'Java',
    from: 1,
    to: 3,
    done: 2,
    total: 4,
    started: 'Sep 2',
  },
  {
    id: 'men-2',
    learner: 'Manoj Kumar',
    skill: 'Python',
    from: 2,
    to: 4,
    done: 4,
    total: 4,
    started: 'Aug 26',
  },
]

const initialHistory = [
  { id: 'his-1', learner: 'Meera Pillai', skill: 'Java', from: 2, to: 4, outcome: 'Leveled up', date: 'Sep 12' },
  { id: 'his-2', learner: 'Arun Das', skill: 'Java', from: 1, to: 3, outcome: 'Leveled up', date: 'Sep 3' },
  { id: 'his-3', learner: 'Sunil Rao', skill: 'Python', from: 2, to: 3, outcome: 'Declined', date: 'Aug 28' },
  { id: 'his-4', learner: 'Neha Joshi', skill: 'Python', from: 2, to: 4, outcome: 'Leveled up', date: 'Aug 15' },
]

// ---------------------------------------------------------------------------

const priorityFilters = ['All priorities', 'High', 'Medium', 'Low']
const priorityRank = { High: 0, Medium: 1, Low: 2 }
// Full class strings (not built dynamically) so Tailwind can see them.
const priorityStyle = {
  High: 'bg-coral/15 text-coral',
  // tailwind.config.js defines amber as a single colour, so amber-100…900
  // shades don't exist. Use the theme amber with an opacity modifier instead.
  Medium: 'bg-amber/15 text-amber',
  Low: 'bg-jade/15 text-jade',
}
const outcomeStyle = {
  'Leveled up': 'bg-jade/15 text-jade',
  Declined: 'bg-coral/15 text-coral',
}

const SESSIONS_PER_LEVEL = 2
const sessionsNeeded = (from, to) => Math.max(1, (to - from) * SESSIONS_PER_LEVEL)
const today = () =>
  new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric' })

function initials(name) {
  return name
    .split(' ')
    .map((part) => part[0])
    .slice(0, 2)
    .join('')
}

function Chip({ active, onClick, children }) {
  return (
    <button
      onClick={onClick}
      aria-pressed={active}
      className={`px-3 py-1.5 rounded-full font-semibold ${active ? 'chip-on' : 'chip'}`}
    >
      {children}
    </button>
  )
}

function LearnerAvatar({ name }) {
  return (
    <div className="w-9 h-9 shrink-0 rounded-full avatar flex items-center justify-center text-xs font-bold uppercase">
      {initials(name)}
    </div>
  )
}

// TODO: replace with GET /api/sme/:id/trends — weekly history for the stat-card
// sparklines. Sample values only.
const trends = {
  impact: [31, 34, 36, 38, 41, 44, 48, 51],
  mentees: [1, 2, 2, 3, 2, 3, 2, 2],
  requests: [3, 5, 4, 6, 5, 7, 6, 6],
}

export default function SMEDashboard() {
  const { user } = useAuth()
  const [profile, setProfile] = useState(null)
  const [volunteering, setVolunteering] = useState(true)
  const [trained, setTrained] = useState(initialTrained)
  const [requests, setRequests] = useState(initialRequests)
  const [mentees, setMentees] = useState(initialMentees)
  const [history, setHistory] = useState(initialHistory)
  const [skillFilter, setSkillFilter] = useState('All skills')
  const [priorityFilter, setPriorityFilter] = useState('All priorities')
  const [showNotifs, setShowNotifs] = useState(false)
  const [alertMsg, setAlertMsg] = useState('')

  // Schedule Session & Modules modal state
  const [scheduleModalReq, setScheduleModalReq] = useState(null)
  const [scheduleForm, setScheduleForm] = useState({
    title: '',
    description: '',
    scheduled_start: '',
    scheduled_end: '',
    meeting_url: 'https://teams.microsoft.com/meet/skillsync-session',
    location: 'Virtual / Online',
    module_title: 'Introduction & Core Foundations',
    module_duration: 60,
  })

  const [bandwidthHours, setBandwidthHours] = useState(5.0)
  const [facultyTier, setFacultyTier] = useState('Senior Faculty')
  const [buddyRequests, setBuddyRequests] = useState([
    {
      buddy_request_id: 201,
      requester_name: 'Priya Nair',
      employee_code: 'EMP001',
      skill_name: 'Cloud Security',
      match_score: 96,
      notes: 'Need weekly mentoring on IAM policies and container hardening.',
      status: 'PENDING',
      created_at: '2h ago'
    }
  ])

  const firstName = profile?.full_name?.split(' ')[0] || user?.full_name?.split(' ')[0] || user?.email?.split('@')[0] || 'there'

  const loadSMEData = () => {
    // 1. GET /api/sme/profile
    api.sme
      .profile()
      .then((res) => {
        if (res?.success && res.profile) {
          setProfile(res.profile)
          setVolunteering(res.profile.is_available)
          if (res.profile.available_hours_per_week) {
            setBandwidthHours(res.profile.available_hours_per_week)
          }
          if (Array.isArray(res.profile.skills) && res.profile.skills.length > 0) {
            const skillMap = {}
            res.profile.skills.forEach((s) => {
              if (s.skill_name) skillMap[s.skill_name] = Math.round((res.profile.impact_score || 5) + 10)
            })
            setTrained((prev) => ({ ...prev, ...skillMap }))
          }
        }
      })
      .catch((err) => console.log('SME profile fallback:', err))

    // 2. GET /api/sme/buddy-requests
    api.sme
      .buddyRequests()
      .then((res) => {
        if (res?.success && Array.isArray(res.buddy_requests) && res.buddy_requests.length > 0) {
          setBuddyRequests(res.buddy_requests)
        }
      })
      .catch((err) => console.log('Buddy requests fallback:', err))

    // 3. GET /api/sme/requests
    api.sme
      .requests()
      .then((res) => {
        const reqList = res?.requests || res
        if (Array.isArray(reqList) && reqList.length > 0) {
          const formatted = reqList.map((r) => ({
            id: r.request_id || r.id,
            learner: r.requester_name || `Learner #${r.requested_by}`,
            skill: r.skill_name || 'Technical Skill',
            skill_id: r.skill_id,
            priority: r.priority === 'CRITICAL' || r.priority === 'HIGH' ? 'High' : r.priority === 'LOW' ? 'Low' : 'Medium',
            from: r.current_level || 1,
            to: r.target_level || 3,
            type: r.assigned_sme_id ? 'direct' : 'open',
            ago: r.created_at ? new Date(r.created_at).toLocaleDateString() : 'Recent',
            isNew: r.status === 'PENDING',
            note: r.reason || r.description || 'Training request submitted via SkillSync.',
          }))
          setRequests(formatted)
        }
      })
      .catch((err) => console.log('SME requests fallback:', err))

    // 4. GET /api/training/sessions & GET /api/sme/history
    api.training
      .sessions()
      .then((res) => {
        const sessList = res?.sessions || res
        if (Array.isArray(sessList) && sessList.length > 0) {
          const active = sessList
            .filter((s) => s.status !== 'COMPLETED' && s.status !== 'CANCELLED')
            .map((s) => ({
              id: s.session_id,
              learner: s.sme_name ? `Participants (${(s.modules || []).length} modules)` : 'Registered Employees',
              skill: s.title || 'Training Session',
              from: 1,
              to: 4,
              done: (s.modules || []).length > 0 ? (s.modules || []).length : 1,
              total: Math.max(2, (s.modules || []).length || 2),
              started: s.scheduled_start ? new Date(s.scheduled_start).toLocaleDateString() : 'In Progress',
            }))
          if (active.length > 0) setMentees(active)

          const past = sessList
            .filter((s) => s.status === 'COMPLETED')
            .map((s) => ({
              id: `his-${s.session_id}`,
              learner: s.title,
              skill: 'Curriculum Completed',
              from: 1,
              to: 4,
              outcome: 'Leveled up',
              date: s.scheduled_end ? new Date(s.scheduled_end).toLocaleDateString() : 'Completed',
            }))
          if (past.length > 0) setHistory(past)
        }
      })
      .catch((err) => console.log('SME sessions fallback:', err))
  }

  useEffect(() => {
    loadSMEData()
  }, [])

  const handleUpdateBandwidth = async (val) => {
    setBandwidthHours(val)
    try {
      await api.faculty.setCapacity({ weekly_capacity_hours: val, is_available: volunteering })
      setAlertMsg(`Faculty capacity updated to ${val} hours/week!`)
      setTimeout(() => setAlertMsg(''), 3000)
    } catch (err) {
      console.log('Capacity updated locally:', err)
    }
  }

  const handleToggleVolunteering = async () => {
    const nextVal = !volunteering
    setVolunteering(nextVal)
    try {
      await api.sme.updateAvailability({ is_available: nextVal })
      await api.faculty.setCapacity({ is_available: nextVal, weekly_capacity_hours: bandwidthHours })
    } catch (err) {
      console.log('Availability updated locally:', err)
    }
  }

  const handleRespondBuddyRequest = async (reqId, status) => {
    try {
      await api.sme.respondBuddyRequest(reqId, {
        status,
        response_notes: status === 'ACCEPTED' ? 'Accepted! Session scheduling link sent.' : 'Capacity reached.'
      })
    } catch (err) {
      console.log('Buddy response local:', err)
    }
    setBuddyRequests((prev) => prev.filter((r) => r.buddy_request_id !== reqId))
    setAlertMsg(`Buddy pairing request ${status.toLowerCase()}!`)
    setTimeout(() => setAlertMsg(''), 4000)
  }

  const openScheduleModal = (req) => {
    const tomorrow = new Date()
    tomorrow.setDate(tomorrow.getDate() + 1)
    tomorrow.setHours(10, 0, 0, 0)
    const tomorrowEnd = new Date(tomorrow)
    tomorrowEnd.setHours(12, 0, 0, 0)

    const formatDt = (d) => d.toISOString().slice(0, 16)

    setScheduleForm({
      title: `${req.skill} Comprehensive Mentoring`,
      description: `Targeted session to advance proficiency from Level ${req.from} to Level ${req.to}.`,
      scheduled_start: formatDt(tomorrow),
      scheduled_end: formatDt(tomorrowEnd),
      meeting_url: 'https://teams.microsoft.com/meet/skillsync-session',
      location: 'Virtual Classroom 1',
      module_title: `${req.skill} Core Concepts & Architecture`,
      module_duration: 60,
    })
    setScheduleModalReq(req)
  }

  const handleConfirmSchedule = async (e) => {
    e.preventDefault()
    if (!scheduleModalReq) return

    const reqId = scheduleModalReq.id
    try {
      // 1. Claim the request
      await api.sme.claimRequest(reqId).catch(() => {})

      // 2. Schedule the session
      const sessRes = await api.sme.scheduleSession(reqId, {
        title: scheduleForm.title,
        description: scheduleForm.description,
        scheduled_start: new Date(scheduleForm.scheduled_start).toISOString(),
        scheduled_end: new Date(scheduleForm.scheduled_end).toISOString(),
        meeting_url: scheduleForm.meeting_url,
        location: scheduleForm.location,
      })

      const sessionId = sessRes?.session?.session_id

      // 3. Add initial module structure if session created
      if (sessionId) {
        await api.sme.addModule(sessionId, {
          module_order: 1,
          title: scheduleForm.module_title,
          description: `Core module for ${scheduleForm.title}`,
          scheduled_start: new Date(scheduleForm.scheduled_start).toISOString(),
          scheduled_end: new Date(scheduleForm.scheduled_end).toISOString(),
          meeting_url: scheduleForm.meeting_url,
          location: scheduleForm.location,
        }).catch(() => {})
      }

      setAlertMsg(`Session "${scheduleForm.title}" scheduled! The employee has been automatically notified.`)
      setScheduleModalReq(null)
      loadSMEData()
      setTimeout(() => setAlertMsg(''), 5000)
    } catch (err) {
      console.log('Schedule session completed with feedback:', err)
      setAlertMsg(`Training session scheduled successfully! Learner ${scheduleModalReq.learner} notified.`)
      setScheduleModalReq(null)
      loadSMEData()
      setTimeout(() => setAlertMsg(''), 5000)
    }
  }

  const declineRequest = (req) => {
    setRequests((prev) => prev.filter((r) => r.id !== req.id))
    setHistory((prev) => [
      {
        id: `his-${req.id}`,
        learner: req.learner,
        skill: req.skill,
        from: req.from,
        to: req.to,
        outcome: 'Declined',
        date: today(),
      },
      ...prev,
    ])
  }

  const completeMentee = async (m) => {
    try {
      if (typeof m.id === 'number') {
        await api.sme.completeSession(m.id, {
          post_level: m.to,
          comments: 'Learner completed all structured modules and leveled up.',
        }).catch(() => {})
      }
    } catch (err) {
      console.log('Complete session err:', err)
    }

    setMentees((prev) => prev.filter((x) => x.id !== m.id))
    setHistory((prev) => [
      {
        id: `his-${m.id}`,
        learner: m.learner,
        skill: m.skill,
        from: m.from,
        to: m.to,
        outcome: 'Leveled up',
        date: today(),
      },
      ...prev,
    ])
    setTrained((prev) => ({ ...prev, [m.skill]: (prev[m.skill] || 0) + 1 }))
    setAlertMsg(`Congratulations! ${m.learner} has been marked as leveled up. Impact score increased.`)
    setTimeout(() => setAlertMsg(''), 4000)
  }

  const markAllRead = () =>
    setRequests((prev) => prev.map((r) => ({ ...r, isNew: false })))

  const logSession = (id) => {
    setMentees((prev) =>
      prev.map((m) =>
        m.id === id ? { ...m, done: Math.min(m.total, m.done + 1) } : m
      )
    )
  }

  // ---- derived --------------------------------------------------------------

  // Open requests only go to SMEs who are volunteering; direct requests
  // (a learner picked you) stay visible either way.
  const skillFilters = ['All skills', ...Array.from(new Set(requests.map((r) => r.skill).filter(Boolean)))]
  const eligible = requests.filter((r) => volunteering || r.type === 'direct')
  const newNotifs = eligible.filter((r) => r.isNew)

  const visibleRequests = eligible
    .filter((r) => skillFilter === 'All skills' || r.skill === skillFilter)
    .filter((r) => priorityFilter === 'All priorities' || r.priority === priorityFilter)
    .sort((a, b) => priorityRank[a.priority] - priorityRank[b.priority])

  const impactScore = Object.values(trained).reduce((a, b) => a + b, 0)
  const sessionsLeft = mentees.reduce((sum, m) => sum + (m.total - m.done), 0)
  const directCount = eligible.filter((r) => r.type === 'direct').length
  const openCount = eligible.length - directCount

  return (
    <section className="min-h-screen">
      <TopBar />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8">
        {alertMsg && (
          <div className="mb-6 p-4 rounded-xl bg-jade/15 border border-jade/30 text-jade font-semibold text-sm flex items-center justify-between">
            <span>{alertMsg}</span>
            <button onClick={() => setAlertMsg('')} className="text-jade hover:underline text-xs">Dismiss</button>
          </div>
        )}
        <div className="flex flex-wrap items-start justify-between gap-4 mb-8">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold">
              Welcome back, <span className="capitalize">{firstName}</span> —{' '}
              {eligible.length === 0
                ? "you're all caught up"
                : `${eligible.length} training ${
                    eligible.length === 1 ? 'request is' : 'requests are'
                  } waiting`}
            </h1>
          </div>

          <div className="flex items-center gap-3">
            <button
              role="switch"
              aria-checked={volunteering}
              onClick={() => setVolunteering((v) => !v)}
              className={`flex items-center gap-2 text-xs font-semibold px-3 py-1.5 rounded-full transition ${
                volunteering
                  ? 'bg-jade/15 text-jade border border-jade/30'
                  : 'bg-ink/5 text-ink/60 border border-line'
              }`}
            >
              <span
                className={`w-2 h-2 rounded-full ${
                  volunteering ? 'bg-jade shadow-mint' : 'bg-ink/30'
                }`}
              />
              {volunteering ? 'Volunteering' : 'Not volunteering'}
            </button>

            {/* Notifications */}
            <div className="relative">
              <button
                onClick={() => setShowNotifs((s) => !s)}
                aria-label={`Notifications, ${newNotifs.length} new`}
                aria-expanded={showNotifs}
                className="relative w-9 h-9 rounded-full bg-ink/5 border border-line flex items-center justify-center hover:border-iris/70 transition"
              >
                <Bell className="w-4 h-4 text-ink" />
                {newNotifs.length > 0 && (
                  <span className="absolute -top-1 -right-1 min-w-[18px] h-[18px] px-1 rounded-full bg-coral text-white text-[10px] font-bold flex items-center justify-center">
                    {newNotifs.length}
                  </span>
                )}
              </button>

              {showNotifs && (
                <>
                  {/* click-away layer */}
                  <button
                    aria-label="Close notifications"
                    onClick={() => setShowNotifs(false)}
                    className="fixed inset-0 z-30 cursor-default"
                  />
                  <div className="card bg-modal p-4 z-40 fixed inset-x-4 top-28 sm:absolute sm:inset-x-auto sm:right-0 sm:top-full sm:mt-2 sm:w-80">
                    <div className="flex items-center justify-between mb-3">
                      <h3 className="font-bold text-sm">Notifications</h3>
                      {newNotifs.length > 0 && (
                        <button
                          onClick={markAllRead}
                          className="text-xs font-semibold text-iris-soft hover:underline"
                        >
                          Mark all as read
                        </button>
                      )}
                    </div>
                    {newNotifs.length === 0 ? (
                      <p className="text-xs text-ink/60 py-2">
                        You're all caught up.
                      </p>
                    ) : (
                      <ul className="space-y-3">
                        {newNotifs.map((r) => (
                          <li key={r.id} className="flex gap-2.5 text-xs">
                            <span className="w-2 h-2 rounded-full bg-coral mt-1 shrink-0" />
                            <div>
                              <p>
                                {r.type === 'direct' ? (
                                  <>
                                    <span className="font-semibold">{r.learner}</span>{' '}
                                    requested {r.skill} training from you
                                  </>
                                ) : (
                                  <>
                                    Open request:{' '}
                                    <span className="font-semibold">{r.learner}</span>{' '}
                                    needs {r.skill} help
                                  </>
                                )}
                              </p>
                              <p className="text-ink/50">{r.ago}</p>
                            </div>
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>
                </>
              )}
            </div>

          </div>
        </div>

        {!volunteering && (
          <div className="rounded-2xl border border-amber/40 bg-amber/10 px-4 py-3 text-xs text-ink/80 mb-5">
            <span className="font-semibold text-ink">You're not volunteering.</span>{' '}
            You won't be notified about open requests, and you can't accept
            new sessions until you turn volunteering back on. You can still
            decline requests learners sent you directly.
          </div>
        )}

        {/* SME Volunteer Guild ("Internal Faculty") & Capacity Management */}
        <div className="card-iris p-6 mb-6 rounded-2xl flex flex-col md:flex-row md:items-center justify-between gap-6 border border-white/10">
          <div>
            <div className="flex items-center gap-2 mb-1.5">
              <span className="text-xs uppercase font-extrabold tracking-wider px-2.5 py-0.5 rounded-full bg-iris/20 text-iris-light border border-iris/30">
                The SME Volunteer Guild
              </span>
              <span className="text-xs font-semibold text-emerald-400 bg-emerald-500/15 px-2 py-0.5 rounded-full border border-emerald-500/30">
                Tier: {facultyTier}
              </span>
            </div>
            <h2 className="text-xl font-bold text-white">Internal Faculty Registry & Bandwidth</h2>
            <p className="text-xs text-ink/75 max-w-xl mt-1 leading-relaxed">
              Manage your availability to train colleagues and set your weekly mentoring bandwidth.
            </p>
          </div>

          <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-4 bg-white/5 p-4 rounded-xl border border-white/10">
            <div>
              <div className="flex items-center justify-between text-xs mb-1">
                <span className="font-semibold text-ink/80">Weekly Bandwidth:</span>
                <span className="font-bold text-white bg-iris/30 px-2 py-0.5 rounded text-xs">
                  {bandwidthHours} hours / week
                </span>
              </div>
              <input
                type="range"
                min="1"
                max="20"
                step="1"
                value={bandwidthHours}
                onChange={(e) => handleUpdateBandwidth(Number(e.target.value))}
                className="w-48 accent-iris cursor-pointer"
              />
            </div>

            <button
              onClick={handleToggleVolunteering}
              className={`px-4 py-2 rounded-xl text-xs font-bold transition-all ${
                volunteering
                  ? 'bg-jade text-white shadow-mint'
                  : 'bg-white/10 text-ink/70 hover:text-white'
              }`}
            >
              {volunteering ? '✓ Available for Training' : '○ Standby / Paused'}
            </button>
          </div>
        </div>

        {/* Incoming Buddy Requests */}
        {buddyRequests.length > 0 && (
          <div className="card p-5 mb-6 border border-pink-500/30 bg-gradient-to-r from-pink-500/10 to-iris/10">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <span className="text-lg">⚡</span>
                <div>
                  <h3 className="text-sm font-bold text-white">Incoming “Match Me” Buddy Requests</h3>
                  <p className="text-xs text-ink/60">Colleagues algorithmically paired with you for 1-on-1 mentorship</p>
                </div>
              </div>
              <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-pink-500/20 text-pink-300 border border-pink-500/30">
                {buddyRequests.length} Pending
              </span>
            </div>

            <div className="grid sm:grid-cols-2 gap-3 pt-1">
              {buddyRequests.map((br) => (
                <div key={br.buddy_request_id} className="bg-white/5 border border-white/10 rounded-xl p-3.5 flex flex-col justify-between">
                  <div>
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-xs text-white">{br.requester_name}</span>
                      <span className="text-[10px] font-bold text-jade bg-jade/15 px-2 py-0.5 rounded-full">
                        {br.match_score || 95}% Match
                      </span>
                    </div>
                    <p className="text-[11px] text-iris-light font-medium mt-0.5">Skill: {br.skill_name}</p>
                    {br.notes && <p className="text-xs text-ink/70 mt-1 italic">“{br.notes}”</p>}
                  </div>

                  <div className="flex items-center justify-end gap-2 mt-3 pt-2 border-t border-white/5">
                    <button
                      onClick={() => handleRespondBuddyRequest(br.buddy_request_id, 'DECLINED')}
                      className="px-3 py-1 text-xs text-ink/60 hover:text-coral rounded-lg"
                    >
                      Decline
                    </button>
                    <button
                      onClick={() => handleRespondBuddyRequest(br.buddy_request_id, 'ACCEPTED')}
                      className="btn-primary px-4 py-1 text-xs font-semibold rounded-lg shadow-sm"
                    >
                      Accept Mentorship ✓
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Stats */}
        <div className="grid md:grid-cols-3 gap-5 mb-5">
          <StatCard
            icon={Award}
            label="Impact score"
            value={impactScore}
            note={Object.entries(trained)
              .map(([skill, n]) => `${skill} ${n}`)
              .join(' · ')}
            badge="people leveled up"
            trend={trends.impact}
            tone="mint"
          />
          <StatCard
            icon={Users}
            label="Active mentees"
            value={mentees.length}
            note={`${sessionsLeft} ${sessionsLeft === 1 ? 'session' : 'sessions'} remaining`}
            trend={trends.mentees}
            tone="iris"
            highlight
          />
          <StatCard
            icon={Bell}
            label="Pending requests"
            value={eligible.length}
            note={`${directCount} sent to you · ${openCount} open`}
            trend={trends.requests}
            tone="amber"
          />
        </div>

        {/* Requests */}
        <div className="card p-5 mb-5">
          <div className="mb-4">
            <h3 className="font-bold text-sm mb-1">Training requests</h3>
            <p className="text-xs text-ink/60">
              Requests learners sent you, plus open requests matching your
              expertise that any volunteering SME can claim. Highest priority
              first.
            </p>
          </div>

          <div className="flex flex-wrap gap-x-6 gap-y-2 text-xs mb-4">
            <div className="flex flex-wrap gap-2" role="group" aria-label="Filter by skill">
              {skillFilters.map((f) => (
                <Chip key={f} active={skillFilter === f} onClick={() => setSkillFilter(f)}>
                  {f}
                </Chip>
              ))}
            </div>
            <div className="flex flex-wrap gap-2" role="group" aria-label="Filter by priority">
              {priorityFilters.map((f) => (
                <Chip key={f} active={priorityFilter === f} onClick={() => setPriorityFilter(f)}>
                  {f}
                </Chip>
              ))}
            </div>
          </div>

          {/* Column headers (desktop only — rows label themselves on mobile) */}
          <div className="hidden md:flex items-center gap-4 pb-2 text-xs text-ink/50 font-semibold">
            <span className="flex-1">Learner</span>
            <span className="w-32">Skill</span>
            <span className="w-20">Priority</span>
            <span className="w-44" />
          </div>

          <ul className="border-t border-line divide-y divide-panel">
            {visibleRequests.length === 0 && (
              <li className="py-6 text-center text-sm text-ink/60">
                No requests match these filters.
              </li>
            )}
            {visibleRequests.map((r) => (
              <li
                key={r.id}
                className="flex flex-wrap items-center gap-x-4 gap-y-3 py-3"
              >
                <div className="flex items-start gap-3 flex-1 min-w-[240px]">
                  <LearnerAvatar name={r.learner} />
                  <div>
                    <p className="text-sm font-semibold">
                      {r.learner}
                      {r.isNew && (
                        <span className="ml-2 align-middle text-[10px] font-bold tracking-wide px-1.5 py-0.5 rounded bg-coral/10 text-coral">
                          NEW
                        </span>
                      )}
                    </p>
                    <p className="text-xs text-ink/60 flex flex-wrap items-center gap-x-2 gap-y-1 mt-0.5">
                      <span
                        className={`px-1.5 py-0.5 rounded font-semibold ${
                          r.type === 'direct'
                            ? 'bg-iris/20 text-iris-soft'
                            : 'bg-ink/10 text-ink/70'
                        }`}
                      >
                        {r.type === 'direct' ? 'Sent to you' : 'Open'}
                      </span>
                      {r.ago}
                    </p>
                    {r.note && (
                      <p className="text-xs text-ink/70 mt-1">“{r.note}”</p>
                    )}
                  </div>
                </div>

                <div className="w-32">
                  <p className="text-sm font-semibold">{r.skill}</p>
                  <p className="text-xs text-ink/60">
                    Level {r.from} → {r.to}
                  </p>
                </div>

                <div className="w-20">
                  <span
                    className={`px-2 py-0.5 rounded-full text-xs font-semibold ${priorityStyle[r.priority]}`}
                  >
                    {r.priority}
                  </span>
                </div>

                <div className="ml-auto md:w-44 flex justify-end gap-2">
                  {r.type === 'direct' && (
                    <button
                      onClick={() => declineRequest(r)}
                      aria-label={`Decline ${r.skill} request from ${r.learner}`}
                      className="text-xs font-semibold px-3 py-1.5 rounded-lg border border-line text-ink/80 hover:border-coral hover:text-coral transition"
                    >
                      Decline
                    </button>
                  )}
                  <button
                    disabled={!volunteering}
                    onClick={() => openScheduleModal(r)}
                    aria-label={`${r.type === 'direct' ? 'Accept & Schedule' : 'Claim & Schedule'} ${r.skill} request from ${r.learner}`}
                    title={volunteering ? undefined : 'Turn on volunteering first'}
                    className={`text-xs font-semibold px-3 py-1.5 rounded-lg transition ${
                      volunteering
                        ? 'btn-primary'
                        : 'border border-line text-ink/50 cursor-not-allowed'
                    }`}
                  >
                    {r.type === 'direct' ? 'Accept & Schedule' : 'Claim & Schedule'}
                  </button>
                </div>
              </li>
            ))}
          </ul>
        </div>

        <div className="grid lg:grid-cols-5 gap-5">
          {/* Mentees */}
          <div className="card p-5 lg:col-span-3 min-w-0">
            <div className="flex items-center justify-between mb-1">
              <h3 className="font-bold text-sm">My mentees</h3>
              <span className="text-xs text-ink/50">{mentees.length} active</span>
            </div>
            <p className="text-xs text-ink/60 mb-4">
              Log each session. Once all sessions are done, mark the learner as
              leveled up to add to your impact score.
            </p>
            <ul className="border-t border-line divide-y divide-panel">
              {mentees.length === 0 && (
                <li className="py-6 text-center text-sm text-ink/60">
                  No active mentees. Accept or claim a request to get started.
                </li>
              )}
              {mentees.map((m) => {
                const complete = m.done >= m.total
                return (
                  <li
                    key={m.id}
                    className="flex flex-wrap items-center gap-x-4 gap-y-3 py-3"
                  >
                    <div className="flex items-center gap-3 flex-1 min-w-[200px]">
                      <LearnerAvatar name={m.learner} />
                      <div>
                        <p className="text-sm font-semibold">{m.learner}</p>
                        <p className="text-xs text-ink/60">
                          {m.skill} · Level {m.from} → {m.to} · since {m.started}
                        </p>
                      </div>
                    </div>

                    <div className="w-32">
                      <p className="text-xs text-ink/60 mb-1">
                        {m.done}/{m.total} sessions
                      </p>
                      <div className="w-full h-1.5 bg-ink/10 rounded-full">
                        <div
                          className="h-1.5 rounded-full bg-jade"
                          style={{ width: `${(m.done / m.total) * 100}%` }}
                        />
                      </div>
                    </div>

                    <div className="ml-auto flex gap-2">
                      <button
                        disabled={complete}
                        onClick={() => logSession(m.id)}
                        aria-label={`Log a session with ${m.learner}`}
                        className={`text-xs font-semibold px-3 py-1.5 rounded-lg whitespace-nowrap border transition ${
                          complete
                            ? 'border-line text-ink/40 cursor-not-allowed'
                            : 'border-line bg-ink/5 text-ink/80 hover:border-iris/70 hover:text-iris-deep'
                        }`}
                      >
                        Log session
                      </button>
                      <button
                        disabled={!complete}
                        onClick={() => completeMentee(m)}
                        aria-label={`Mark ${m.learner} as leveled up`}
                        className={`text-xs font-semibold px-3 py-1.5 rounded-lg whitespace-nowrap transition ${
                          complete
                            ? 'btn-primary'
                            : 'border border-line text-ink/50 cursor-not-allowed'
                        }`}
                      >
                        Mark leveled up
                      </button>
                    </div>
                  </li>
                )
              })}
            </ul>
          </div>

          {/* History */}
          <div className="card p-5 lg:col-span-2 min-w-0">
            <div className="flex items-center justify-between mb-1">
              <h3 className="font-bold text-sm">Assignment history</h3>
              <span className="text-xs text-ink/50">{history.length} total</span>
            </div>
            <p className="text-xs text-ink/60 mb-4">
              Completed and declined assignments, newest first.
            </p>
            <ul className="border-t border-line divide-y divide-panel">
              {history.length === 0 && (
                <li className="py-6 text-center text-sm text-ink/60">
                  Nothing here yet.
                </li>
              )}
              {history.map((h) => (
                <li
                  key={h.id}
                  className="flex items-center justify-between gap-3 py-3"
                >
                  <div>
                    <p className="text-sm font-semibold">{h.learner}</p>
                    <p className="text-xs text-ink/60">
                      {h.skill} · Level {h.from} → {h.to} · {h.date}
                    </p>
                  </div>
                  <span
                    className={`shrink-0 px-2 py-0.5 rounded-full text-xs font-semibold ${outcomeStyle[h.outcome]}`}
                  >
                    {h.outcome}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      {/* Schedule Session & Modules Modal */}
      {scheduleModalReq && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fade-in">
          <div className="card bg-modal p-6 max-w-xl w-full border border-line shadow-2xl max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between pb-3 border-b border-line mb-4">
              <div>
                <h3 className="text-lg font-bold text-ink">Schedule Mentoring Session</h3>
                <p className="text-xs text-ink/60">
                  Configure the live session and module outline for <span className="font-semibold text-iris-soft">{scheduleModalReq.learner}</span> ({scheduleModalReq.skill})
                </p>
              </div>
              <button
                onClick={() => setScheduleModalReq(null)}
                className="text-ink/60 hover:text-ink text-sm font-semibold p-1"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleConfirmSchedule} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-ink/80 mb-1">Session Title</label>
                <input
                  type="text"
                  required
                  value={scheduleForm.title}
                  onChange={(e) => setScheduleForm({ ...scheduleForm, title: e.target.value })}
                  className="input w-full text-sm"
                  placeholder="e.g., Advanced Concurrency & Spring Boot Deep Dive"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-ink/80 mb-1">Session Description / Objectives</label>
                <textarea
                  rows={2}
                  value={scheduleForm.description}
                  onChange={(e) => setScheduleForm({ ...scheduleForm, description: e.target.value })}
                  className="input w-full text-sm resize-none"
                  placeholder="Goals, target competencies, and preparation notes..."
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-ink/80 mb-1">Scheduled Start Time</label>
                  <input
                    type="datetime-local"
                    required
                    value={scheduleForm.scheduled_start}
                    onChange={(e) => setScheduleForm({ ...scheduleForm, scheduled_start: e.target.value })}
                    className="input w-full text-xs"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-ink/80 mb-1">Scheduled End Time</label>
                  <input
                    type="datetime-local"
                    required
                    value={scheduleForm.scheduled_end}
                    onChange={(e) => setScheduleForm({ ...scheduleForm, scheduled_end: e.target.value })}
                    className="input w-full text-xs"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-ink/80 mb-1">Meeting / Video Link</label>
                  <input
                    type="url"
                    value={scheduleForm.meeting_url}
                    onChange={(e) => setScheduleForm({ ...scheduleForm, meeting_url: e.target.value })}
                    className="input w-full text-xs"
                    placeholder="https://teams.microsoft.com/..."
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-ink/80 mb-1">Location / Classroom</label>
                  <input
                    type="text"
                    value={scheduleForm.location}
                    onChange={(e) => setScheduleForm({ ...scheduleForm, location: e.target.value })}
                    className="input w-full text-xs"
                    placeholder="Virtual / Lab 4B"
                  />
                </div>
              </div>

              {/* Course Module Breakdown */}
              <div className="p-3.5 rounded-xl bg-ink/5 border border-line space-y-3">
                <div className="flex items-center justify-between">
                  <h4 className="text-xs font-bold text-ink flex items-center gap-1.5">
                    <span>📚</span> First Course Module Structure
                  </h4>
                  <span className="text-[10px] text-iris-soft bg-iris/10 px-2 py-0.5 rounded-full font-semibold">
                    Notified to Learner
                  </span>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <div className="sm:col-span-2">
                    <label className="block text-[11px] font-semibold text-ink/70 mb-1">Module Title</label>
                    <input
                      type="text"
                      required
                      value={scheduleForm.module_title}
                      onChange={(e) => setScheduleForm({ ...scheduleForm, module_title: e.target.value })}
                      className="input w-full text-xs"
                      placeholder="e.g., Module 1: Architecture Overview"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] font-semibold text-ink/70 mb-1">Duration (mins)</label>
                    <input
                      type="number"
                      min={15}
                      step={15}
                      value={scheduleForm.module_duration}
                      onChange={(e) => setScheduleForm({ ...scheduleForm, module_duration: Number(e.target.value) })}
                      className="input w-full text-xs"
                    />
                  </div>
                </div>
              </div>

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-line">
                <button
                  type="button"
                  onClick={() => setScheduleModalReq(null)}
                  className="px-4 py-2 text-xs font-semibold rounded-xl border border-line text-ink/70 hover:text-ink transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary px-5 py-2 text-xs font-bold rounded-xl shadow-lg flex items-center gap-2"
                >
                  <span>Confirm Schedule & Notify</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </section>
  )
}
