import React from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'
import Logo from './Logo.jsx'
import { LogOut } from './Icons.jsx'

const ROLE_LABEL = {
  employee: 'Employee',
  sme: 'Subject Matter Expert',
  manager: 'Manager',
  admin: 'Administrator',
}

export default function TopBar() {
  const navigate = useNavigate()
  const location = useLocation()
  const { user, logout } = useAuth()

  const handleSignOut = () => {
    logout()
    navigate('/login')
  }

  const name = user?.full_name || user?.email?.split('@')[0] || user?.employee_code || 'You'
  const isSME = user?.allRoles?.includes('SME') || user?.role === 'sme'
  const isManager = user?.allRoles?.includes('MANAGER') || user?.role === 'manager'
  const currentPath = location.pathname

  return (
    <header className="sticky top-0 z-40 border-b border-line bg-sand/60 backdrop-blur-xl">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        <div className="flex items-center gap-2.5">
          <Logo />
          <span className="font-display font-bold tracking-tight text-[15px]">SkillSync</span>
        </div>

        <div className="flex items-center gap-2 sm:gap-3">
          {/* Dynamic Switcher for SME Portal */}
          {isSME && (
            currentPath.includes('/dashboard/sme') ? (
              <button
                onClick={() => navigate('/dashboard/employee')}
                className="text-xs font-semibold px-3 py-1.5 rounded-full border border-line bg-ink/[0.04] text-ink hover:border-iris transition"
              >
                👤 Employee View
              </button>
            ) : (
              <button
                onClick={() => navigate('/dashboard/sme')}
                className="text-xs font-semibold px-3 py-1.5 rounded-full bg-jade/15 border border-jade/40 text-jade hover:bg-jade/25 transition"
              >
                🎓 SME Portal
              </button>
            )
          )}

          {/* Dynamic Switcher for Manager Portal */}
          {isManager && (
            currentPath.includes('/dashboard/manager') ? (
              <button
                onClick={() => navigate('/dashboard/employee')}
                className="text-xs font-semibold px-3 py-1.5 rounded-full border border-line bg-ink/[0.04] text-ink hover:border-iris transition"
              >
                📚 My Learning
              </button>
            ) : (
              <button
                onClick={() => navigate('/dashboard/manager')}
                className="text-xs font-semibold px-3 py-1.5 rounded-full bg-iris/15 border border-iris/40 text-iris-soft hover:bg-iris/25 transition"
              >
                📊 Manager View
              </button>
            )
          )}

          <span className="hidden sm:flex items-center gap-2 text-xs font-semibold px-3 py-1.5 rounded-full bg-iris/10 border border-iris/20 text-iris-soft">
            <span className="w-1.5 h-1.5 rounded-full bg-iris-soft" />
            {currentPath.includes('/dashboard/employee')
              ? 'Employee'
              : currentPath.includes('/dashboard/sme')
              ? 'SME'
              : currentPath.includes('/dashboard/manager')
              ? 'Manager'
              : currentPath.includes('/dashboard/admin')
              ? 'Administrator'
              : ROLE_LABEL[user?.role] || 'Member'}
          </span>

          <div className="flex items-center gap-2.5 pl-1">
            <div className="avatar w-8 h-8 rounded-full flex items-center justify-center text-[11px] font-bold uppercase">
              {name.slice(0, 2)}
            </div>
            <span className="hidden md:block text-xs text-ink/70 max-w-[160px] truncate">
              {name}
            </span>
          </div>

          <button
            onClick={handleSignOut}
            className="flex items-center gap-1.5 border border-line bg-ink/[0.03] rounded-full px-3.5 py-1.5 text-xs font-semibold text-ink/80 hover:border-iris/60 hover:text-iris-deep transition"
          >
            <LogOut className="w-3.5 h-3.5" />
            Sign out
          </button>
        </div>
      </div>
    </header>
  )
}
