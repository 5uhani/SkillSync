import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'
import api from '../services/api.js'
import Logo from '../components/Logo.jsx'
import StatCard from '../components/StatCard.jsx'
import { Zap } from '../components/Icons.jsx'

export default function Login({ defaultAdmin = false }) {
  const navigate = useNavigate()
  const { login } = useAuth()

  const [isAdminMode, setIsAdminMode] = useState(defaultAdmin)
  const [employeeCode, setEmployeeCode] = useState(defaultAdmin ? 'ADMIN001' : 'EMP001')
  const [password, setPassword] = useState('Password@123')
  const [availableRoles, setAvailableRoles] = useState([])
  const [selectedRole, setSelectedRole] = useState(defaultAdmin ? 'ADMIN' : '')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [showPassword, setShowPassword] = useState(false)

  useEffect(() => {
    if (defaultAdmin) {
      setIsAdminMode(true)
      setEmployeeCode('ADMIN001')
      setSelectedRole('ADMIN')
    }
  }, [defaultAdmin])

  // Dynamically check roles when employee code changes
  useEffect(() => {
    const trimmed = employeeCode.trim()
    if (!trimmed) {
      setAvailableRoles([])
      setSelectedRole('')
      return
    }

    const timer = setTimeout(() => {
      api.auth
        .roles(trimmed)
        .then((res) => {
          if (res?.success && Array.isArray(res.roles) && res.roles.length > 1) {
            setAvailableRoles(res.roles)
            setSelectedRole(res.roles.includes('MANAGER') ? 'MANAGER' : res.roles[0])
          } else {
            setAvailableRoles([])
            setSelectedRole('')
          }
        })
        .catch(() => {
          setAvailableRoles([])
          setSelectedRole('')
        })
    }, 400)

    return () => clearTimeout(timer)
  }, [employeeCode])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!employeeCode || !password) {
      setError('Enter your ID and password.')
      return
    }
    setError('')
    setLoading(true)

    try {
      let res = null
      let activeRole = 'employee'

      if (isAdminMode) {
        // Authenticate via dedicated Admin portal endpoint
        res = await api.auth.adminLogin({
          employee_code: employeeCode.trim(),
          password,
        })
        activeRole = 'admin'
      } else {
        // Authenticate via Standard employee/manager/SME endpoint
        res = await api.auth.login({
          employee_code: employeeCode.trim(),
          password,
          role: selectedRole || undefined,
        })
      }

      if (res && res.success && res.access_token) {
        const tokenRoles = res.user?.roles || []
        
        if (selectedRole) {
          activeRole = selectedRole.toLowerCase()
        } else if (tokenRoles.includes('ADMIN')) {
          activeRole = 'admin'
        } else if (tokenRoles.includes('MANAGER')) {
          activeRole = 'manager'
        } else if (tokenRoles.includes('SME')) {
          activeRole = 'sme'
        } else {
          activeRole = 'employee'
        }

        const userData = {
          ...res.user,
          role: activeRole,
          allRoles: tokenRoles,
        }

        login(userData, res.access_token)
        navigate(`/dashboard/${activeRole}`)
      } else {
        setError(res?.message || 'Login failed. Please verify your credentials.')
      }
    } catch (err) {
      const errMsg = err?.data?.message || err?.message || 'Invalid credentials.'
      setError(errMsg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="min-h-screen flex items-center justify-center px-4 sm:px-6 py-10">
      <div className="card w-full max-w-5xl grid md:grid-cols-[1.05fr_1fr] overflow-hidden">
        {/* Brand panel */}
        <div className="card-iris !rounded-none !border-0 !shadow-none p-8 sm:p-10 flex flex-col justify-between gap-10 relative overflow-hidden">
          <div>
            <div className="flex items-center gap-2.5 mb-12">
              <Logo size={32} />
              <span className="font-display font-bold tracking-tight text-lg">SkillSync</span>
            </div>
            <h1 className="text-[2rem] sm:text-4xl font-extrabold leading-[1.1] mb-4">
              Every skill, mapped and matched.
            </h1>
            <p className="text-ink/70 text-sm max-w-sm leading-relaxed">
              One living profile per employee — benchmarked against your projects, and against the
              market.
            </p>
          </div>

          {/* Product preview stat card */}
          <div className="max-w-[19rem]">
            <StatCard
              icon={Zap}
              label="Skill gap health"
              value="78"
              suffix="%"
              note="Up 6 points this quarter"
              trend={[52, 55, 54, 60, 64, 63, 70, 72, 78]}
              tone="mint"
            />
          </div>

          <ul className="space-y-3 text-sm">
            <li className="flex items-center gap-3">
              <span className="w-2 h-2 rounded-full bg-jade shadow-mint" />
              <span className="text-ink/80">Skill gaps found before they cost a promotion</span>
            </li>
            <li className="flex items-center gap-3">
              <span className="w-2 h-2 rounded-full bg-amber" />
              <span className="text-ink/80">Mentors matched by claim, not assignment</span>
            </li>
            <li className="flex items-center gap-3">
              <span className="w-2 h-2 rounded-full bg-coral" />
              <span className="text-ink/80">Heatmaps that show where deserts form</span>
            </li>
          </ul>
        </div>

        {/* Form panel */}
        <div className="p-8 sm:p-10 flex flex-col justify-center">
          {/* Segmented Control for Portal Mode */}
          <div className="flex bg-ink/5 p-1 rounded-xl border border-line mb-6">
            <button
              type="button"
              onClick={() => {
                setIsAdminMode(false)
                setEmployeeCode('EMP001')
                setPassword('Password@123')
                setSelectedRole('')
                setError('')
              }}
              className={`flex-1 py-2 text-xs font-bold rounded-lg transition-all ${
                !isAdminMode
                  ? 'bg-white text-ink shadow-sm dark:bg-iris dark:text-white'
                  : 'text-ink/60 hover:text-ink'
              }`}
            >
              Standard Portal
            </button>
            <button
              type="button"
              onClick={() => {
                setIsAdminMode(true)
                setEmployeeCode('ADMIN001')
                setPassword('Password@123')
                setSelectedRole('ADMIN')
                setError('')
              }}
              className={`flex-1 py-2 text-xs font-bold rounded-lg transition-all ${
                isAdminMode
                  ? 'bg-white text-ink shadow-sm dark:bg-iris dark:text-white'
                  : 'text-ink/60 hover:text-ink'
              }`}
            >
              🛡️ Admin Portal
            </button>
          </div>

          <div className="mb-4">
            <h2 className="text-2xl font-bold">
              {isAdminMode ? 'Admin Login Portal' : 'Sign in'}
            </h2>
            <p className="text-sm text-ink/60 mt-1">
              {isAdminMode
                ? 'Authorized administrator login for system governance.'
                : 'Enter your Employee ID and password.'}
            </p>
          </div>

          <form onSubmit={handleSubmit} noValidate>
            <label htmlFor="employeeCode" className="text-xs font-semibold text-ink/70 mb-1.5 block">
              {isAdminMode ? 'Administrator ID' : 'Employee ID or Email'}
            </label>
            <input
              id="employeeCode"
              type="text"
              value={employeeCode}
              onChange={(e) => setEmployeeCode(e.target.value)}
              className="w-full border border-line rounded-xl px-3.5 py-3 text-sm mb-4 outline-none focus:border-iris"
              placeholder={isAdminMode ? 'e.g. ADMIN001' : 'e.g. EMP001, MGR001, SME001'}
              autoComplete="username"
              required
            />

            <label htmlFor="password" className="text-xs font-semibold text-ink/70 mb-1.5 block">
              Password
            </label>
            <div className="relative mb-3">
              <input
                id="password"
                type={showPassword ? 'text' : 'password'}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full border border-line rounded-xl px-3.5 py-3 pr-10 text-sm outline-none focus:border-iris"
                placeholder="••••••••••"
                autoComplete="current-password"
                required
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-ink/50 hover:text-ink text-xs p-1 focus:outline-none"
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? (
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.75} d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l18 18" />
                  </svg>
                ) : (
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.75} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.75} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                  </svg>
                )}
              </button>
            </div>

            {/* Dynamic Role Dropdown — only visible if user has multiple roles and not in admin portal */}
            {!isAdminMode && availableRoles.length > 1 && (
              <div className="mb-4">
                <label htmlFor="roleSelect" className="text-xs font-semibold text-iris-deep mb-1.5 block">
                  Select Login Role
                </label>
                <select
                  id="roleSelect"
                  value={selectedRole}
                  onChange={(e) => setSelectedRole(e.target.value)}
                  className="w-full border border-iris/50 bg-iris/5 rounded-xl px-3.5 py-2.5 text-sm font-medium outline-none focus:border-iris text-ink"
                >
                  {availableRoles.map((r) => (
                    <option key={r} value={r}>
                      {r === 'MANAGER' ? 'Manager (Team & Project Lead)' : r === 'EMPLOYEE' ? 'Employee (Learning & Self-Skills)' : r}
                    </option>
                  ))}
                </select>
              </div>
            )}

            {error && (
              <div role="alert" className="p-3 bg-coral/10 border border-coral/30 rounded-xl mb-3">
                <p className="text-xs text-coral font-semibold">{error}</p>
                {error.includes('Admin Login portal') && !isAdminMode && (
                  <button
                    type="button"
                    onClick={() => {
                      setIsAdminMode(true)
                      setSelectedRole('ADMIN')
                      setError('')
                    }}
                    className="mt-2 text-xs font-bold text-iris dark:text-mint underline hover:opacity-80 block"
                  >
                    Switch to Admin Login Portal →
                  </button>
                )}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className={`btn-primary w-full rounded-xl py-3 text-sm font-semibold mt-2 ${
                loading ? 'opacity-70 cursor-wait' : ''
              }`}
            >
              {loading ? 'Authenticating...' : isAdminMode ? 'Sign in as Administrator →' : 'Sign in →'}
            </button>
          </form>
        </div>
      </div>
    </section>
  )
}
