import { Link, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth'

export default function Layout() {
  const { user, isAdmin, logout } = useAuth()
  const navigate = useNavigate()

  const out = async () => {
    await logout()
    navigate('/login')
  }

  const link = 'px-3 py-2 rounded hover:bg-slate-700 text-sm'

  return (
    <div className="min-h-screen flex flex-col">
      <nav className="bg-slate-800 text-white px-4 py-3 flex items-center gap-2 flex-wrap">
        <Link to="/" className="font-bold mr-4">
          AI Content &amp; Code Analyzer
        </Link>
        <Link to="/" className={link}>Dashboard</Link>
        <Link to="/text" className={link}>Text Analysis</Link>
        <Link to="/code" className={link}>Code Analysis</Link>
        <Link to="/verify" className={link}>Verify</Link>
        <Link to="/history" className={link}>History</Link>
        {isAdmin && <Link to="/admin" className={link}>Admin</Link>}
        <span className="ml-auto text-sm text-slate-300">
          {user?.email} ({user?.role})
        </span>
        <button onClick={out} className="px-3 py-2 rounded bg-slate-600 hover:bg-slate-500 text-sm">
          Logout
        </button>
      </nav>
      <main className="flex-1 max-w-5xl w-full mx-auto p-4">
        <Outlet />
      </main>
    </div>
  )
}
