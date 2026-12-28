import axios from 'axios'

// Empty baseURL = same-origin (/api), which works in dev via Vite's proxy
// and in production when FastAPI serves the built frontend. Set VITE_API_URL
// only when hosting the frontend separately from the backend.
const api = axios.create({
  baseURL: (import.meta.env.VITE_API_URL || '').trim().replace(/\/+$/, ''),
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    // Ignore auth endpoints themselves (bad password is not an expired session).
    const url = err.config?.url || ''
    const isAuthCall = url.includes('/api/auth/login') || url.includes('/api/auth/register')
    if (err.response?.status === 401 && !isAuthCall) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.dispatchEvent(new Event('auth:expired'))
    }
    return Promise.reject(err)
  }
)

export const errMsg = (e, fallback = 'Something went wrong') => {
  const d = e.response?.data?.detail
  if (typeof d === 'string') return d
  if (Array.isArray(d)) {
    return d
      .map((item) => (typeof item === 'object' && item?.msg ? item.msg : String(item)))
      .join(', ')
  }
  if (typeof d === 'object' && d !== null) {
    return d.message || d.msg || JSON.stringify(d)
  }
  return fallback
}

export default api
