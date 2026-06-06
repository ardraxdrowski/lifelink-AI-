import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { Droplets, Eye, EyeOff, AlertCircle } from 'lucide-react'

const ROLE_ROUTES = {
  admin:       '/app/admin',
  coordinator: '/app/dashboard',
  donor:       '/app/donor-home',
  patient:     '/app/patient-home',
}

export default function Login() {
  const { login } = useAuth()
  const navigate  = useNavigate()
  const [form,    setForm]    = useState({ email: '', password: '' })
  const [show,    setShow]    = useState(false)
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState('')

  const handleSubmit = async e => {
    e.preventDefault()
    setLoading(true); setError('')
    try {
      const data = await login(form.email, form.password)
      navigate(ROLE_ROUTES[data.role] || '/app/dashboard')
    } catch (err) {
      setError(err.response?.data?.detail || 'Invalid credentials')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex">
      {/* ── Left panel ── */}
      <div className="hidden lg:flex w-1/2 bg-navy relative overflow-hidden flex-col justify-between p-12">
        <div className="absolute inset-0 opacity-10"
          style={{ backgroundImage: 'radial-gradient(circle at 30% 50%, #B22234 0%, transparent 60%), radial-gradient(circle at 80% 20%, #2E3D6B 0%, transparent 50%)' }}
        />
        <div className="relative">
          <div className="flex items-center gap-3 mb-16">
            <div className="w-10 h-10 bg-blood rounded-xl flex items-center justify-center shadow-blood">
              <Droplets size={20} className="text-white" />
            </div>
            <span className="font-display text-white text-xl">LifeLink AI</span>
          </div>
          <h1 className="font-display text-white text-5xl leading-tight mb-6">
            Every drop<br />
            <span className="text-blood-light">counts.</span>
          </h1>
          <p className="text-white/50 text-lg leading-relaxed max-w-sm">
            Intelligent blood donation coordination for Thalassemia patients across India.
          </p>
        </div>

        <div className="relative grid grid-cols-3 gap-4">
          {[['1,00,000+','Patients'], ['98%','Match Rate'], ['< 2hrs','Response Time']].map(([val, label]) => (
            <div key={label} className="bg-white/5 rounded-xl p-4 border border-white/10">
              <p className="font-display text-white text-2xl">{val}</p>
              <p className="text-white/40 text-xs mt-1">{label}</p>
            </div>
          ))}
        </div>
      </div>

      {/* ── Right panel ── */}
      <div className="flex-1 flex items-center justify-center p-8 bg-surface-off">
        <div className="w-full max-w-sm">
          <div className="lg:hidden flex items-center gap-2 mb-8">
            <div className="w-8 h-8 bg-blood rounded-lg flex items-center justify-center">
              <Droplets size={16} className="text-white" />
            </div>
            <span className="font-display text-navy text-lg">LifeLink AI</span>
          </div>

          <h2 className="font-display text-navy text-3xl mb-1">Welcome back</h2>
          <p className="text-navy/50 text-sm mb-8">Sign in to your account</p>

          {error && (
            <div className="flex items-center gap-2 bg-blood-muted text-blood rounded-lg px-4 py-3 mb-5 text-sm animate-slide-up">
              <AlertCircle size={15} />
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-medium text-navy/60 mb-1.5 uppercase tracking-wide">Email</label>
              <input
                type="email" required value={form.email}
                onChange={e => setForm(f => ({ ...f, email: e.target.value }))}
                placeholder="you@example.com"
                className="input"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-navy/60 mb-1.5 uppercase tracking-wide">Password</label>
              <div className="relative">
                <input
                  type={show ? 'text' : 'password'} required value={form.password}
                  onChange={e => setForm(f => ({ ...f, password: e.target.value }))}
                  placeholder="••••••••"
                  className="input pr-10"
                />
                <button type="button" onClick={() => setShow(s => !s)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-navy/30 hover:text-navy/60">
                  {show ? <EyeOff size={15} /> : <Eye size={15} />}
                </button>
              </div>
            </div>

            <button type="submit" disabled={loading} className="btn-primary w-full mt-2">
              {loading
                ? <span className="flex items-center justify-center gap-2"><span className="spinner" /> Signing in…</span>
                : 'Sign in'
              }
            </button>
          </form>

          {/* Demo credentials */}
          <div className="mt-6 p-4 bg-navy-muted rounded-xl">
            <p className="text-xs font-medium text-navy/60 mb-2 uppercase tracking-wide">Demo accounts</p>
            <div className="space-y-1">
              {[
                ['Coordinator', 'coordinator@kozhikode.lifelink.ai', 'Coord@1234'],
                ['Donor',       'donor1@lifelink.ai',                'Donor@1234'],
                ['Patient',     'patient1@lifelink.ai',              'Patient@1234'],
                ['Admin',       'admin@lifelink.ai',                 'Admin@1234'],
              ].map(([role, email, pwd]) => (
                <button key={role} onClick={() => setForm({ email, password: pwd })}
                  className="w-full flex items-center justify-between px-3 py-1.5 rounded-lg
                             hover:bg-white hover:shadow-card text-left transition-all duration-150 group">
                  <span className="text-xs text-navy/60 group-hover:text-navy">{role}</span>
                  <span className="text-[10px] text-navy/30 font-mono">{email.split('@')[0]}</span>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}