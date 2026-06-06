import { useState, useEffect } from 'react'
import { dashboardAPI } from '../api'
import { BarChart2, Users, Droplets, TrendingUp, MapPin } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'

const COLORS = ['#B22234','#1A2340','#D4A017','#16a34a','#7c3aed','#0369a1','#c2410c','#0f766e']

export default function AdminView() {
  const [data,    setData]    = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    dashboardAPI.admin().then(r => setData(r.data)).finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="flex items-center justify-center h-64"><div className="spinner" /></div>

  const stats    = data?.stats || {}
  const heatmap  = data?.national_heatmap || []
  const bgData   = heatmap.flatMap(c => Object.entries(c.blood_groups || {}))
    .reduce((acc, [bg, n]) => { const ex = acc.find(a => a.bg === bg); if (ex) ex.count += n; else acc.push({ bg, count: n }); return acc; }, [])
    .sort((a,b) => b.count - a.count)

  return (
    <div className="space-y-6 animate-fade-in">
      <h1 className="font-display text-navy text-2xl">National Overview</h1>

      {/* Stats */}
      <div className="grid grid-cols-5 gap-4">
        {[
          { label: 'Total Donors',   value: stats.total_donors,   icon: Users,     color: 'text-navy' },
          { label: 'Active Donors',  value: stats.active_donors,  icon: Droplets,  color: 'text-green-600' },
          { label: 'Patients',       value: stats.total_patients, icon: Users,     color: 'text-blood' },
          { label: 'Open Requests',  value: stats.open_requests,  icon: BarChart2, color: 'text-orange-500' },
          { label: 'Match Rate',     value: `${stats.match_rate_pct}%`, icon: TrendingUp, color: 'text-green-600' },
        ].map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="stat-card">
            <Icon size={18} className={`${color} mb-2`} />
            <p className="stat-value">{value ?? '—'}</p>
            <p className="stat-label">{label}</p>
          </div>
        ))}
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-2 gap-5">
        {/* Blood group demand */}
        <div className="card">
          <h2 className="font-display text-navy text-base mb-4">Blood Group Demand</h2>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={bgData}>
              <XAxis dataKey="bg" tick={{ fontSize: 11, fontFamily: 'DM Sans' }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="count" radius={[4,4,0,0]}>
                {bgData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* City heatmap */}
        <div className="card">
          <h2 className="font-display text-navy text-base mb-4">City Demand Heatmap</h2>
          <div className="space-y-2 overflow-y-auto max-h-48">
            {heatmap.sort((a,b) => b.critical - a.critical).map(city => (
              <div key={city.city} className="flex items-center gap-3">
                <MapPin size={12} className="text-navy/40 flex-shrink-0" />
                <p className="text-sm text-navy flex-1 truncate">{city.city}</p>
                <div className="flex items-center gap-1.5">
                  {city.critical > 0 && <span className="badge-blood">{city.critical} critical</span>}
                  {city.high > 0     && <span className="badge-gold">{city.high} high</span>}
                  <span className="text-xs text-navy/40">{city.total_patients} patients</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}