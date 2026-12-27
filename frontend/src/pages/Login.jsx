import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../auth'
import api, { errMsg } from '../api'

export default function Login() {
  const [mode, setMode] = useState('login')
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [otp, setOtp] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [resetToken, setResetToken] = useState('')
  const [forgotStep, setForgotStep] = useState(1)
  const [info, setInfo] = useState('')
  const [error, setError] = useState('')
  const { login, register } = useAuth()
  const navigate = useNavigate()

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      if (mode === 'login') {
        await login(email, password)
        navigate('/')
      } else {
        await register(name, email, password)
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        setMode('login')
        setPassword('')
        setInfo('Account created. Please log in.')
      }
    } catch (err) {
      setError(errMsg(err, 'Authentication failed'))
    }
  }

  const sendCode = async (e) => {
    e.preventDefault()
    setError('')
    setInfo('')
    try {
      const { data } = await api.post('/api/auth/forgot-password', { email })
      setInfo(data.message)
      setForgotStep(2)
    } catch (err) {
      setError(errMsg(err, 'Request failed'))
    }
  }

  const verifyCode = async (e) => {
    e.preventDefault()
    setError('')
    try {
      const { data } = await api.post('/api/auth/verify-otp', { email, otp })
      setResetToken(data.reset_token)
      setForgotStep(3)
    } catch (err) {
      setError(errMsg(err, 'Invalid code'))
    }
  }

  const resetPassword = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/api/auth/reset-password', {
        reset_token: resetToken, new_password: newPassword,
      })
      setMode('login')
      setForgotStep(1)
      setInfo('Password reset. Please log in with your new password.')
    } catch (err) {
      setError(errMsg(err, 'Reset failed'))
    }
  }

  const input = 'w-full border rounded px-3 py-2 mb-3'

  if (mode === 'forgot') {
    return (
      <div className="min-h-screen flex items-center justify-center p-4">
        <div className="bg-white rounded shadow p-6 w-full max-w-sm">
          <h1 className="text-xl font-bold mb-1">Reset password</h1>
          {info && <p className="text-green-700 text-sm mb-3">{info}</p>}
          {forgotStep === 1 && (
            <form onSubmit={sendCode}>
              <input className={input} placeholder="Account email" type="email" value={email}
                onChange={(e) => setEmail(e.target.value)} required />
              {error && <p className="text-red-600 text-sm mb-3">{error}</p>}
              <button className="w-full bg-indigo-600 text-white rounded py-2">Send code</button>
            </form>
          )}
          {forgotStep === 2 && (
            <form onSubmit={verifyCode}>
              <p className="text-sm text-slate-500 mb-3">Enter the 6-digit code sent to {email}.</p>
              <input className={input} placeholder="6-digit code" value={otp}
                onChange={(e) => setOtp(e.target.value)} required minLength={4} />
              {error && <p className="text-red-600 text-sm mb-3">{error}</p>}
              <button className="w-full bg-indigo-600 text-white rounded py-2">Verify code</button>
            </form>
          )}
          {forgotStep === 3 && (
            <form onSubmit={resetPassword}>
              <input className={input} placeholder="New password (min 8 chars)" type="password"
                value={newPassword} onChange={(e) => setNewPassword(e.target.value)}
                required minLength={8} />
              {error && <p className="text-red-600 text-sm mb-3">{error}</p>}
              <button className="w-full bg-green-600 text-white rounded py-2">Set new password</button>
            </form>
          )}
          <button type="button" onClick={() => { setMode('login'); setForgotStep(1); setError(''); setInfo('') }}
            className="w-full text-sm text-indigo-600 mt-3 underline">
            Back to login
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <form onSubmit={submit} className="bg-white rounded shadow p-6 w-full max-w-sm">
        <h1 className="text-xl font-bold mb-1">AI Content &amp; Code Analyzer</h1>
        <p className="text-sm text-slate-500 mb-4">
          {mode === 'login' ? 'Sign in to continue' : 'Create your account'}
        </p>
        {mode === 'register' && (
          <input className={input} placeholder="Name" value={name}
            onChange={(e) => setName(e.target.value)} required minLength={2} />
        )}
        <input className={input} placeholder="Email" type="email" value={email}
          onChange={(e) => setEmail(e.target.value)} required />
        <input className={input} placeholder="Password (min 8 chars)" type="password"
          value={password} onChange={(e) => setPassword(e.target.value)}
          required minLength={8} />
        {error && <p className="text-red-600 text-sm mb-3">{error}</p>}
        <button className="w-full bg-indigo-600 text-white rounded py-2 hover:bg-indigo-500">
          {mode === 'login' ? 'Login' : 'Register'}
        </button>
        {mode === 'login' && (
          <button type="button" onClick={() => { setMode('forgot'); setError(''); setInfo('') }}
            className="w-full text-sm text-slate-500 mt-2 underline">
            Forgot password?
          </button>
        )}
        <button type="button" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}
          className="w-full text-sm text-indigo-600 mt-3 underline">
          {mode === 'login' ? 'No account? Register' : 'Have an account? Login'}
        </button>
      </form>
    </div>
  )
}
