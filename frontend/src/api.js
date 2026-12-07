// Every call to the Flask API lives here, so the address is in one place.
const API = 'http://localhost:8000'

async function request(path, options = {}) {
  const res = await fetch(`${API}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    // Flask sends {"error": "..."} on 400/404; show that message if we got one.
    const body = await res.json().catch(() => ({}))
    throw new Error(body.error || `Request failed (${res.status})`)
  }
  return res.status === 204 ? null : res.json()
}

export const getStudents = () => request('/students')
export const getSubjects = () => request('/subjects')
export const getTeachers = () => request('/teachers')

export const createStudent = (student) =>
  request('/students', { method: 'POST', body: JSON.stringify(student) })

export const updateStudent = (id, student) =>
  request(`/students/${id}`, { method: 'PUT', body: JSON.stringify(student) })

export const deleteStudent = (id) =>
  request(`/students/${id}`, { method: 'DELETE' })

// The audio player loads this URL directly; Flask answers with MP3 from Polly.
export const speechUrl = (subjectId) => `${API}/subjects/${subjectId}/speech`
