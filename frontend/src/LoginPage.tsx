import { ArrowRight, Eye, EyeOff, Radio, ShieldCheck } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { ApiError } from './api'
import { useAuth } from './AuthContext'
import Brand from './Brand'

export default function LoginPage() {
  const { signIn } = useAuth()
  const [showPassword, setShowPassword] = useState(false)
  const [loggingIn, setLoggingIn] = useState(false)
  const [error, setError] = useState('')

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (loggingIn) return
    const form = new FormData(event.currentTarget)
    setLoggingIn(true)
    setError('')
    try {
      await signIn(String(form.get('username')).trim(), String(form.get('password')))
    } catch (failure) {
      setError(failure instanceof ApiError && failure.status === 0
        ? 'Unable to reach NetPulse. Check your connection and try again.'
        : 'Sign-in failed. Check your username and password.')
    } finally {
      setLoggingIn(false)
    }
  }

  return (
    <main className="login-layout" id="overview">
      <div className="login-shell">
        <section className="login-visual" aria-label="NetPulse network operations">
          <Brand />
          <div className="login-visual-copy">
            <p className="eyebrow"><Radio size={15} /> Network operations</p>
            <h2>NetPulse dashboard</h2>
            <p>Device inventory, status and alert analytics in one place.</p>
          </div>
          <div className="radar" aria-hidden="true" />
        </section>
        <section className="login-panel" aria-labelledby="login-title">
          <span className="login-icon"><ShieldCheck size={22} /></span>
          <h1 id="login-title">Sign in</h1>
          <p>Use your NetPulse account to open the dashboard.</p>
          <form className="login-form" onSubmit={submit}>
            <label htmlFor="login-user">Username</label>
            <input id="login-user" name="username" autoComplete="username" maxLength={64} required />
            <label htmlFor="login-password">Password</label>
            <div className="password-field">
              <input id="login-password" name="password" type={showPassword ? 'text' : 'password'}
                autoComplete="current-password" maxLength={1024} required />
              <button type="button" aria-label={showPassword ? 'Hide password' : 'Show password'}
                aria-pressed={showPassword} onClick={() => setShowPassword(value => !value)}>
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>
            {error && <p className="notice error" role="alert">{error}</p>}
            <button className="button login-submit" disabled={loggingIn}>
              {loggingIn ? 'Signing in…' : 'Sign in'} <ArrowRight size={17} />
            </button>
          </form>
        </section>
      </div>
    </main>
  )
}
