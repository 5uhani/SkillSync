import React from 'react'
import { Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

export default function ProtectedRoute({ allowedRoles, children }) {
  const { user } = useAuth()

  if (!user) return <Navigate to="/login" replace />
  if (allowedRoles) {
    const userRoles = [
      user.role?.toLowerCase(),
      ...(user.allRoles || []).map((r) => r.toLowerCase()),
    ]
    if (userRoles.includes('manager') || userRoles.includes('sme')) {
      userRoles.push('employee')
    }
    const hasAccess = allowedRoles.some((role) => userRoles.includes(role.toLowerCase()))
    if (!hasAccess) {
      return <Navigate to="/login" replace />
    }
  }
  return children
}
