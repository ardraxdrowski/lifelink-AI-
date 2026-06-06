import { useState, useEffect } from 'react'
import { dashboardAPI, requestAPI } from '../api'
import { MapPin, Clock, AlertTriangle, Users, Plus, ChevronRight, RefreshCw } from 'lucide-react'
import LiveMap from '../components/map/LiveMap'
import DemandCalendar from '../components/dashboard/DemandCalendar'
import RequestCard from '../components/dashboard/RequestCard'

export default function CoordinatorDashboard() {
  const [data,    setData]    = useState(null)
  const [loading, setLoading] = useState(true)
  const [city,    setCity]    = useState('Kozhikode')

  const load = async () => {
    setLoading(true)
    try {
      const r = await dashboardAPI.coordinator(city)
      setData(r.data)
    } catch (e) { console.error(e) }
    finally { setLoading(false) }
  }

  useEffect(() => { load() }, [city])

  if (loading) return (
    <div className="flex items-center justify-center h-64">
      <div className="text-center">
        <div className="spinner mx-auto mb-3" />
        <p className="text-navy/50 text-sm">Loading dashboard…</p>
      </div>
    </div>
  )

  const stats = data?.stats || {}
  const schedule = data?.demand_forecast?.schedule || []
  const requests = data?.recent_requests || []
  const mapDonors = data?.donors_map || []

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-navy text-2xl">Dashboard</h1>
          <p className="text-navy/50 text-sm mt-0.5">
            {city} • {new Date().toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long' })}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <select value={city} onChange={e => setCity(e.target.value)}
            className="input w-40 text-sm">
            {['Kozhikode','Thrissur','Kochi','Bangalore','Chennai'].map(c =>
              <option key={c}>{c}</option>
            )}
          </select>
          <button onClick={load} className="btn-secondary p-2.5">
            <RefreshCw size={15} />
          </button>
          <button className="btn-primary flex items-center gap-2">
            <Plus size={15} /> New Request
          </button>
        </div>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-4 gap-4">
        {[
          { label: 'Critical', value: stats.critical_requests ?? 0, icon: AlertTriangle, color: 'text-red-500', bg: 'bg-red-50' },
          { label: 'Open Requests', value: stats.open_requests ?? 0, icon: Clock, color: 'text-orange-500', bg: 'bg-orange-50' },
          { label: 'Confirmed', value: stats.confirmed_requests ?? 0, icon: ChevronRight, color: 'text-green-500', bg: 'bg-green-50' },
          { label: 'Available Donors', value: stats.active_donors ?? 0, icon: Users, color: 'text-navy', bg: 'bg-navy-muted' },
        ].map(({ label, value, icon: Icon, color, bg }) => (
          <div key={label} className="stat-card">
            <div className={`w-9 h-9 ${bg} rounded-lg flex items-center justify-center mb-3`}>
              <Icon size={16} className={color} />
            </div>
            <p className="stat-value">{value}</p>
            <p className="stat-label">{label}</p>
          </div>
        ))}
      </div>

      {/* Map + Calendar row */}
      <div className="grid grid-cols-5 gap-5">
        <div className="col-span-3">
          <div className="card p-0 overflow-hidden">
            <div className="px-5 py-3.5 border-b border-navy/5 flex items-center gap-2">
              <MapPin size={14} className="text-blood" />
              <span className="text-sm font-medium text-navy">Live Donor Map</span>
            </div>
            <LiveMap donors={mapDonors} requests={requests} />
          </div>
        </div>
        <div className="col-span-2">
          <DemandCalendar schedule={schedule} />
        </div>
      </div>

      {/* Recent requests */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h2 className="font-display text-navy text-lg">Active Requests</h2>
          <button className="text-xs text-blood hover:underline">View all →</button>
        </div>
        <div className="space-y-2">
          {requests.length === 0
            ? <p className="text-navy/40 text-sm text-center py-8">No active requests</p>
            : requests.map(r => <RequestCard key={r.id} request={r} />)
          }
        </div>
      </div>
    </div>
  )
}