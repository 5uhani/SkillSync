// Central API client for SkillSync connecting to Flask Swagger/OpenAPI backend.

const BASE_URL = import.meta.env.VITE_API_BASE_URL || ''

function authHeaders() {
  const token = localStorage.getItem('skillsync_token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

async function request(path, { method = 'GET', body, params } = {}) {
  let url = `${BASE_URL}${path}`

  if (params) {
    const qs = new URLSearchParams(
      Object.entries(params).filter(([, v]) => v !== undefined && v !== null)
    ).toString()
    if (qs) url += `?${qs}`
  }

  const res = await fetch(url, {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...authHeaders(),
    },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })

  let data = null
  try {
    data = await res.json()
  } catch {
    // response was not JSON
  }

  if (!res.ok) {
    const detail = data?.message || data?.error || (data?.errors && JSON.stringify(data.errors)) || ''
    const err = new Error(detail || `${method} ${path} failed with ${res.status}`)
    err.status = res.status
    err.data = data
    throw err
  }

  if (res.status === 204) return null
  return data
}

export const api = {
  auth: {
    login: (body) => request('/api/auth/login', { method: 'POST', body }),
    adminLogin: (body) => request('/api/auth/admin/login', { method: 'POST', body }),
    roles: (employeeCode) => request(`/api/auth/roles/${employeeCode}`),
  },

  employee: {
    profile: () => request('/api/employee/profile'),
    skills: () => request('/api/employee/skills'),
    addSkill: (body) => request('/api/employee/skills', { method: 'POST', body }),
    requestTraining: (body) => request('/api/employee/training/request', { method: 'POST', body }),
    upcomingTraining: () => request('/api/employee/training/upcoming'),
    trainingHistory: () => request('/api/employee/training/history'),
    roadmap: () => request('/api/employee/roadmap'),
    smes: (params) => request('/api/employee/smes', { params }),
    notifications: () => request('/api/employee/notifications'),
    readNotification: (id) => request(`/api/employee/notifications/${id}/read`, { method: 'PATCH' }),
    matchMe: (body) => request('/api/employee/match-me', { method: 'POST', body }),
    buddyRequests: () => request('/api/employee/buddy-requests'),
    sendBuddyRequest: (body) => request('/api/employee/buddy-requests', { method: 'POST', body }),
  },

  manager: {
    projects: () => request('/api/manager/projects'),
    skillGaps: () => request('/api/manager/skill-gaps'),
    projectSkillGaps: (id) => request(`/api/manager/projects/${id}/skill-gaps`),
    skillHeatmap: () => request('/api/manager/skill-heatmap'),
    teamSkills: (deptId) => request(`/api/manager/team/${deptId}/skills`),
  },

  sme: {
    profile: () => request('/api/sme/profile'),
    updateAvailability: (body) => request('/api/sme/availability', { method: 'PATCH', body }),
    requests: () => request('/api/sme/requests'),
    claimRequest: (id) => request(`/api/sme/requests/${id}/claim`, { method: 'POST' }),
    scheduleSession: (id, body) => request(`/api/sme/requests/${id}/schedule`, { method: 'POST', body }),
    addModule: (sessionId, body) => request(`/api/sme/sessions/${sessionId}/modules`, { method: 'POST', body }),
    history: () => request('/api/sme/history'),
    completeSession: (sessionId, body) => request(`/api/sme/sessions/${sessionId}/complete`, { method: 'POST', body }),
    submitFeedback: (sessionId, body) => request(`/api/sme/sessions/${sessionId}/feedback`, { method: 'POST', body }),
    buddyRequests: () => request('/api/sme/buddy-requests'),
    respondBuddyRequest: (id, body) => request(`/api/sme/buddy-requests/${id}/respond`, { method: 'POST', body }),
  },

  quiz: {
    skills: () => request('/api/quiz/skills'),
    start: (skillId, params) => request(`/api/quiz/start/${skillId}`, { params }),
    submit: (body) => request('/api/quiz/submit', { method: 'POST', body }),
    leaderboard: (params) => request('/api/quiz/leaderboard', { params }),
    history: () => request('/api/quiz/history'),
  },

  faculty: {
    guild: (params) => request('/api/faculty/guild', { params }),
    setCapacity: (body) => request('/api/faculty/capacity', { method: 'PATCH', body }),
    analytics: () => request('/api/faculty/analytics'),
  },

  external: {
    searchCourses: (params) => request('/api/external/courses/search', { params }),
  },

  ai: {
    marketTrends: (params) => request('/api/ai/market-trends', { params }),
    recommendations: () => request('/api/ai/recommendations'),
    parseResume: (body) => request('/api/ai/parse-resume', { method: 'POST', body }),
  },

  admin: {
    dashboard: () => request('/api/admin/dashboard'),
    employees: () => request('/api/admin/employees'),
    createEmployee: (body) => request('/api/admin/employees', { method: 'POST', body }),
    getEmployee: (id) => request(`/api/admin/employees/${id}`),
    updateEmployee: (id, body) => request(`/api/admin/employees/${id}`, { method: 'PUT', body }),
    deleteEmployee: (id) => request(`/api/admin/employees/${id}`, { method: 'DELETE' }),
    getEmployeeSkills: (id) => request(`/api/admin/employees/${id}/skills`),
    updateEmployeeSkills: (id, body) => request(`/api/admin/employees/${id}/skills`, { method: 'PUT', body }),
    getEmployeeRoles: (id) => request(`/api/admin/employees/${id}/roles`),
    updateEmployeeRoles: (id, body) => request(`/api/admin/employees/${id}/roles`, { method: 'PUT', body }),
    getResume: (id) => request(`/api/admin/employees/${id}/resume`),
    roles: () => request('/api/admin/roles'),
    departments: () => request('/api/admin/departments'),
    locations: () => request('/api/admin/locations'),
    skills: () => request('/api/admin/skills'),
    createSkill: (body) => request('/api/admin/skills', { method: 'POST', body }),
    updateSkill: (id, body) => request(`/api/admin/skills/${id}`, { method: 'PUT', body }),
    deleteSkill: (id) => request(`/api/admin/skills/${id}`, { method: 'DELETE' }),
    courses: () => request('/api/admin/courses'),
    createCourse: (body) => request('/api/admin/courses', { method: 'POST', body }),
    updateCourse: (id, body) => request(`/api/admin/courses/${id}`, { method: 'PUT', body }),
    deleteCourse: (id) => request(`/api/admin/courses/${id}`, { method: 'DELETE' }),
  },

  training: {
    myRequests: () => request('/api/training/my-requests'),
    sessions: () => request('/api/training/sessions'),
  },

  chat: {
    ask: (body) => request('/api/chat/', { method: 'POST', body }),
  },
}

export default api
