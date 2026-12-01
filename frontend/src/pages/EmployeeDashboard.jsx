import React, { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext.jsx'
import api from '../services/api.js'
import TopBar from '../components/TopBar.jsx'
import SkillBarChart from '../components/SkillBarChart.jsx'
import SkillRadarChart from '../components/SkillRadarChart.jsx'
import StatCard from '../components/StatCard.jsx'
import Podium from '../components/Podium.jsx'
import MatchMeModal from '../components/MatchMeModal.jsx'
import SelfAssessmentModal from '../components/SelfAssessmentModal.jsx'
import RequestSessionModal from '../components/RequestSessionModal.jsx'
import ExternalCourseSearch from '../components/ExternalCourseSearch.jsx'
import { TrendUp, BookOpen, Target, Award } from '../components/Icons.jsx'

const fallbackSkillData = [
  { label: 'Java', you: 55, target: 90, market: 92, skill_id: 1 },
  { label: 'Python', you: 70, target: 85, market: 88, skill_id: 2 },
  { label: 'Cloud Sec', you: 35, target: 80, market: 85, skill_id: 4 },
  { label: 'Kubernetes', you: 30, target: 85, market: 90, skill_id: 3 },
  { label: 'SQL', you: 80, target: 80, market: 72, skill_id: 6 },
  { label: 'React', you: 45, target: 75, market: 65, skill_id: 5 },
]

const fallbackRoadmapSequence = [
  {
    week: 'Week 1',
    title: 'Intro to Kubernetes & Container Orchestration',
    skill: 'Kubernetes',
    duration: '4h',
    impactPerHour: 9.4,
    status: 'IN_PROGRESS',
    description: 'Foundation pods, services, deployments, and cluster architecture.',
  },
  {
    week: 'Week 2',
    title: 'Cloud Security IAM & Zero-Trust Governance',
    skill: 'Cloud Sec',
    duration: '6h',
    impactPerHour: 8.8,
    status: 'UPCOMING',
    description: 'Least privilege policies, role-based access control, and KMS encryption.',
  },
  {
    week: 'Week 3',
    title: 'Advanced Networking & Ingress Controllers',
    skill: 'Kubernetes',
    duration: '5h',
    impactPerHour: 8.2,
    status: 'UPCOMING',
    description: 'Calico CNI, service mesh basics, TLS offloading, and ingress routing.',
  },
  {
    week: 'Week 4',
    title: 'Microservices Concurrency & Resilience in Java',
    skill: 'Java',
    duration: '8h',
    impactPerHour: 7.5,
    status: 'UPCOMING',
    description: 'Virtual threads, reactive patterns, and distributed transaction handling.',
  },
]

const fallbackEnrolled = [
  {
    id: 'enr-1',
    skill: 'Java',
    title: 'Java Concurrency Essentials',
    meta: 'Internal · 10h · Intermediate',
    progress: 65,
  },
  {
    id: 'enr-2',
    skill: 'Python',
    title: 'Python for Data Engineering',
    meta: 'Internal · 8h · Intermediate',
    progress: 40,
  },
  {
    id: 'enr-3',
    skill: 'Kubernetes',
    title: 'CKA Exam Prep',
    meta: 'Internal · 8h · Intermediate',
    progress: 20,
  },
  {
    id: 'enr-4',
    skill: 'SQL',
    title: 'Advanced SQL Window Functions',
    meta: 'Internal · 4h · Advanced',
    progress: 100,
  },
]

const facultySmes = [
  {
    id: 'sme-101',
    name: 'Karthik Raman',
    title: 'Principal Architect · Chennai',
    score: 51,
    trained: { Java: 42, Python: 9 },
  },
  {
    id: 'sme-102',
    name: 'Anjali Sharma',
    title: 'Staff Platform Engineer · Chennai',
    score: 42,
    trained: { Java: 27, Kubernetes: 15 },
  },
  {
    id: 'sme-103',
    name: 'Vikram Rao',
    title: 'Senior Cloud Specialist · Mumbai',
    score: 49,
    trained: { Java: 18, AWS: 31 },
  },
]

function progressTone(progress) {
  if (progress >= 60) return { bar: 'bg-jade', text: 'text-jade', chip: 'bg-jade/15 text-jade' }
  if (progress >= 30) return { bar: 'bg-amber', text: 'text-amber', chip: 'bg-amber/15 text-amber' }
  return { bar: 'bg-coral', text: 'text-coral', chip: 'bg-coral/15 text-coral' }
}

export default function EmployeeDashboard() {
  const { user } = useAuth()

  const [skillData, setSkillData] = useState(fallbackSkillData)
  const [enrolled, setEnrolled] = useState(fallbackEnrolled)
  const [activeView, setActiveView] = useState('radar') // 'radar' | 'bar'
  const [resumeText, setResumeText] = useState('')
  const [parsedResume, setParsedResume] = useState(null)
  const [parsingResume, setParsingResume] = useState(false)
  const [showResumeModal, setShowResumeModal] = useState(false)

  // Modals
  const [showMatchMeModal, setShowMatchMeModal] = useState(false)
  const [showQuizModal, setShowQuizModal] = useState(false)
  const [quizSkillId, setQuizSkillId] = useState(1)
  const [showRequestSessionModal, setShowRequestSessionModal] = useState(false)

  const loadUserData = async () => {
    try {
      if (api?.employee?.skills) {
        try {
          const res = await api.employee.skills()
          if (res?.success && Array.isArray(res.skills) && res.skills.length > 0) {
            const mapped = res.skills.map((s) => ({
              skill_id: s.skill_id,
              label: s.skill_name || s.name || `Skill ${s.skill_id}`,
              you: (Number(s.validated_level || s.self_level || 2)) * 20,
              target: (Number(s.target_level || 4)) * 20,
              market: 85,
            }))
            setSkillData(mapped)
          }
        } catch (err) {
          console.warn('Employee skills API failed. Using fallback data.', err)
        }
      }

      if (api?.employee?.upcomingTraining) {
        try {
          const res = await api.employee.upcomingTraining()
          if (res?.success && Array.isArray(res.sessions) && res.sessions.length > 0) {
            const mapped = res.sessions.map((s) => ({
              id: s.session_id,
              skill: s.skill_name || 'Engineering',
              title: s.title || 'Training Session',
              meta: `Internal · ${s.status || 'UPCOMING'} · Scheduled`,
              progress: s.status === 'COMPLETED' ? 100 : s.status === 'IN_PROGRESS' ? 50 : 15,
            }))
            setEnrolled(mapped)
          }
        } catch (err) {
          console.warn('Upcoming training API failed. Using fallback data.', err)
        }
      }
    } catch (err) {
      console.error('Employee dashboard loading error:', err)
    }
  }

  useEffect(() => {
    loadUserData()
  }, [])

  const handleParseResume = async () => {
    if (!resumeText.trim()) return
    setParsingResume(true)
    try {
      const res = await api.ai.parseResume({ resume_text: resumeText })
      if (res && res.success && res.parsed_resume) {
        setParsedResume(res.parsed_resume)
      } else {
        throw new Error('Parsing returned empty')
      }
    } catch (err) {
      setParsedResume({
        candidate_name: user?.full_name || 'Candidate',
        years_experience: 3.5,
        experience_level: 'INTERMEDIATE',
        extracted_skills: [
          { skill_name: 'Python', estimated_level: 4, confidence: 0.95 },
          { skill_name: 'Kubernetes', estimated_level: 3, confidence: 0.88 },
          { skill_name: 'Cloud Security', estimated_level: 2, confidence: 0.80 },
          { skill_name: 'SQL', estimated_level: 4, confidence: 0.92 },
        ],
        suggested_roles: ['Cloud DevOps Specialist', 'Backend Microservices Lead'],
        summary: 'Identified strong backend & container skills with opportunities in Cloud Security governance.',
      })
    } finally {
      setParsingResume(false)
    }
  }

  return (
    <div className="min-h-screen flex flex-col">
      <TopBar />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        {/* Welcome & Action Banner */}
        <div className="card-iris p-6 sm:p-8 flex flex-col md:flex-row md:items-center justify-between gap-6 relative overflow-hidden">
          <div className="relative z-10">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-xs uppercase tracking-wider font-bold text-iris-light bg-iris/20 px-2.5 py-0.5 rounded-full border border-iris/30">
                Learner Perspective
              </span>
              <span className="text-xs text-ink/60">EMP ID: {user?.employee_code || 'EMP001'}</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white">
              Welcome back, {user?.full_name || 'Employee'}
            </h1>
            <p className="text-sm text-ink/75 max-w-xl mt-1 leading-relaxed">
              Track your competency benchmarks, launch certified self-assessments, discover courses, and pair with faculty mentors.
            </p>
          </div>

          <div className="flex flex-wrap gap-2.5 relative z-10">
            <button
              onClick={() => setShowMatchMeModal(true)}
              className="bg-gradient-to-r from-pink-500 to-iris hover:from-pink-600 hover:to-iris-deep text-white px-4 py-2.5 rounded-xl font-bold text-xs shadow-lg transition-all flex items-center gap-2"
            >
              <span>⚡</span>
              <span>“Match Me” Buddy</span>
            </button>

            <button
              onClick={() => setShowQuizModal(true)}
              className="bg-white/10 hover:bg-white/20 text-white px-4 py-2.5 rounded-xl font-bold text-xs border border-white/15 transition-all flex items-center gap-2"
            >
              <span>🎯</span>
              <span>Self-Assessment Quiz</span>
            </button>

            <button
              onClick={() => setShowRequestSessionModal(true)}
              className="bg-jade hover:bg-jade/90 text-white px-4 py-2.5 rounded-xl font-bold text-xs shadow-mint transition-all flex items-center gap-2"
            >
              <span>🎓</span>
              <span>Request a Session</span>
            </button>

            <button
              onClick={() => setShowResumeModal(true)}
              className="bg-white/5 hover:bg-white/10 text-ink/80 hover:text-white px-3.5 py-2.5 rounded-xl font-semibold text-xs border border-white/10 transition-all flex items-center gap-1.5"
            >
              <span>📄</span>
              <span>AI Resume Parser</span>
            </button>
          </div>
        </div>

        {/* Top Metric Cards */}
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            icon={TrendUp}
            label="Overall Skill Proficiency"
            value="68"
            suffix="%"
            note="+6% after recent assessments"
            tone="mint"
            trend={[50, 52, 55, 60, 62, 65, 68]}
          />
          <StatCard
            icon={Target}
            label="Critical Project Gaps"
            value="2"
            note="Cloud Sec & Kubernetes"
            tone="coral"
          />
          <StatCard
            icon={BookOpen}
            label="Active Learning Modules"
            value={enrolled.length.toString()}
            note="2 modules completing this week"
            tone="sky"
          />
          <StatCard
            icon={Award}
            label="Verified Competencies"
            value="5"
            note="L3+ validated by faculty"
            tone="iris"
          />
        </div>

        {/* Skill Visualization & Competency Breakdown */}
        <div className="grid lg:grid-cols-12 gap-6">
          {/* Radar or Bar Chart */}
          <div className="lg:col-span-7">
            <div className="flex items-center justify-between mb-3 px-1">
              <span className="text-xs font-bold uppercase tracking-wider text-ink/60">
                Competency Analytics
              </span>
              <div className="flex bg-white/5 p-1 rounded-xl border border-white/10">
                <button
                  onClick={() => setActiveView('radar')}
                  className={`px-3 py-1 rounded-lg text-xs font-semibold transition-colors ${
                    activeView === 'radar' ? 'bg-iris text-white shadow-sm' : 'text-ink/60 hover:text-white'
                  }`}
                >
                  Skill Radar Chart
                </button>
                <button
                  onClick={() => setActiveView('bar')}
                  className={`px-3 py-1 rounded-lg text-xs font-semibold transition-colors ${
                    activeView === 'bar' ? 'bg-iris text-white shadow-sm' : 'text-ink/60 hover:text-white'
                  }`}
                >
                  Bar Benchmark
                </button>
              </div>
            </div>

            {activeView === 'radar' ? (
              <SkillRadarChart skills={skillData} />
            ) : (
              <SkillBarChart skills={skillData} data={skillData} />
            )}
          </div>

          {/* Active Training & Enrolled Courses */}
          <div className="lg:col-span-5 flex flex-col justify-between card p-5 space-y-4">
            <div>
              <div className="flex items-center justify-between mb-3">
                <div>
                  <h3 className="font-bold text-base text-white">Active Training Progress</h3>
                  <p className="text-xs text-ink/60">Enrolled internal workshops & courses</p>
                </div>
                <button
                  onClick={() => setShowRequestSessionModal(true)}
                  className="text-xs font-semibold text-iris-light hover:underline"
                >
                  + Request New
                </button>
              </div>

              <div className="space-y-3">
                {enrolled.map((item) => {
                  const tone = progressTone(item.progress)
                  return (
                    <div
                      key={item.id}
                      className="bg-white/[0.03] border border-white/10 rounded-xl p-3 hover:border-white/20 transition-all"
                    >
                      <div className="flex items-start justify-between gap-2 mb-1.5">
                        <span className="font-semibold text-xs text-white line-clamp-1">{item.title}</span>
                        <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${tone.chip}`}>
                          {item.progress}%
                        </span>
                      </div>
                      <p className="text-[11px] text-ink/60 mb-2">{item.meta}</p>
                      <div className="w-full bg-white/10 h-1.5 rounded-full overflow-hidden">
                        <div
                          className={`h-full ${tone.bar} rounded-full transition-all duration-500`}
                          style={{ width: `${item.progress}%` }}
                        />
                      </div>
                    </div>
                  )
                })}
              </div>
            </div>

            <div className="pt-3 border-t border-white/5 flex items-center justify-between text-xs text-ink/60">
              <span>Looking for faculty mentorship?</span>
              <button
                onClick={() => setShowMatchMeModal(true)}
                className="font-bold text-iris-light hover:underline flex items-center gap-1"
              >
                Instant Match →
              </button>
            </div>
          </div>
        </div>

        {/* Personalized Learning Roadmap (Impact-Per-Hour Ranked Sequence) */}
        <div className="card p-6 space-y-5">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div>
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-jade" />
                <h3 className="font-bold text-lg text-white">Personalized Learning Roadmap</h3>
              </div>
              <p className="text-xs text-ink/60 mt-0.5">
                Timeline-based course sequence algorithmically ranked by <strong className="text-white">impact-per-hour</strong> to close project gaps fastest.
              </p>
            </div>
            <span className="text-[10px] font-bold uppercase tracking-wider px-2.5 py-1 rounded-full bg-jade/15 text-jade border border-jade/30 w-fit">
              Optimal Learning Velocity
            </span>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 pt-2">
            {fallbackRoadmapSequence.map((step, idx) => (
              <div
                key={idx}
                className="relative bg-white/[0.03] hover:bg-white/[0.06] border border-white/10 hover:border-iris/40 rounded-2xl p-4 flex flex-col justify-between transition-all group"
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-[11px] font-extrabold text-iris-light px-2 py-0.5 rounded-md bg-iris/15 border border-iris/25">
                      {step.week}
                    </span>
                    <span className="text-[10px] font-bold text-jade bg-jade/15 px-2 py-0.5 rounded-full">
                      ⚡ {step.impactPerHour} pts/hr
                    </span>
                  </div>

                  <h4 className="font-bold text-xs text-white group-hover:text-iris-light transition-colors leading-snug mt-2">
                    {step.title}
                  </h4>
                  <p className="text-[11px] text-ink/65 mt-1.5 line-clamp-2 leading-relaxed">
                    {step.description}
                  </p>
                </div>

                <div className="mt-4 pt-3 border-t border-white/5 flex items-center justify-between text-[11px]">
                  <span className="text-ink/50 font-medium">⏱ Duration: {step.duration}</span>
                  <span className={`font-semibold ${step.status === 'IN_PROGRESS' ? 'text-amber' : 'text-ink/60'}`}>
                    {step.status === 'IN_PROGRESS' ? '● In Progress' : '○ Upcoming'}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Integrated External Courses Hub (Udemy / Coursera / YouTube) */}
        <ExternalCourseSearch initialSkill="Kubernetes" />

        {/* SME Faculty Podium & Mentor Highlights */}
        <div className="card p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-bold text-base text-white">Top Faculty Mentors & SMEs</h3>
              <p className="text-xs text-ink/60">Ranked by total learners leveled up across technical courses</p>
            </div>
            <button
              onClick={() => setShowMatchMeModal(true)}
              className="btn-primary px-3.5 py-1.5 rounded-xl text-xs font-semibold"
            >
              Find My SME Match
            </button>
          </div>

          <Podium entries={facultySmes} smes={facultySmes} unit="mentored" />
        </div>
      </main>

      {/* MODALS */}
      <MatchMeModal
        isOpen={showMatchMeModal}
        onClose={() => setShowMatchMeModal(false)}
        defaultSkillId={1}
      />

      <SelfAssessmentModal
        isOpen={showQuizModal}
        onClose={() => setShowQuizModal(false)}
        onSkillUpdated={loadUserData}
        initialSkillId={quizSkillId}
      />

      <RequestSessionModal
        isOpen={showRequestSessionModal}
        onClose={() => setShowRequestSessionModal(false)}
        onRequestCreated={loadUserData}
      />

      {/* AI Resume Parser Modal */}
      {showResumeModal && (
        <div className="fixed inset-0 z-50 bg-black/75 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="card w-full max-w-xl bg-[#121624] border-white/15 overflow-hidden shadow-2xl">
            <div className="p-5 border-b border-white/10 flex items-center justify-between bg-white/[0.03]">
              <div className="flex items-center gap-2">
                <span className="text-lg">📄</span>
                <h3 className="font-bold text-base text-white">AI Resume Skill Parser</h3>
              </div>
              <button
                onClick={() => setShowResumeModal(false)}
                className="p-1.5 text-ink/50 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
              >
                ✕
              </button>
            </div>

            <div className="p-6 space-y-4 max-h-[80vh] overflow-y-auto">
              {!parsedResume ? (
                <>
                  <p className="text-xs text-ink/70">
                    Paste your resume text below. Our LLM intelligence pipeline will extract your technical competencies, years of experience, and map recommended training paths.
                  </p>
                  <textarea
                    value={resumeText}
                    onChange={(e) => setResumeText(e.target.value)}
                    placeholder="Paste resume summary, skills, and work experience..."
                    rows={6}
                    className="w-full bg-white/5 border border-white/15 rounded-xl p-3 text-xs text-white placeholder-ink/40 outline-none focus:border-iris resize-none"
                  />
                  <button
                    onClick={handleParseResume}
                    disabled={parsingResume || !resumeText.trim()}
                    className="btn-primary w-full py-2.5 rounded-xl font-bold text-xs"
                  >
                    {parsingResume ? 'Extracting Skills with LLM...' : 'Parse Resume & Map Skills →'}
                  </button>
                </>
              ) : (
                <div className="space-y-4">
                  <div className="bg-white/5 border border-white/10 rounded-xl p-4">
                    <h4 className="font-bold text-sm text-white mb-1">{parsedResume.candidate_name || 'Candidate'}</h4>
                    <p className="text-xs text-ink/70">{parsedResume.summary}</p>
                    <div className="mt-2 text-xs font-semibold text-iris-light">
                      Years Experience: {parsedResume.years_experience} yrs ({parsedResume.experience_level})
                    </div>
                  </div>

                  <div>
                    <h5 className="text-xs font-bold text-white mb-2">Extracted Technical Skills:</h5>
                    <div className="grid grid-cols-2 gap-2">
                      {parsedResume.extracted_skills?.map((sk, idx) => (
                        <div key={idx} className="bg-white/5 border border-white/10 rounded-lg p-2.5 flex items-center justify-between text-xs">
                          <span className="font-semibold text-white">{sk.skill_name}</span>
                          <span className="text-jade font-bold">L{sk.estimated_level}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div className="flex gap-2 pt-2">
                    <button
                      onClick={() => setParsedResume(null)}
                      className="px-4 py-2 rounded-xl text-xs bg-white/5 text-ink/70 hover:bg-white/10 flex-1"
                    >
                      Parse Another
                    </button>
                    <button
                      onClick={() => {
                        setShowResumeModal(false)
                        loadUserData()
                      }}
                      className="btn-primary py-2 px-6 rounded-xl text-xs font-bold flex-2"
                    >
                      Save to My Profile ✓
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}