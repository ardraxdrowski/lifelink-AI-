import { useState, useEffect } from 'react'
import { donorAPI } from '../api/donors'
import BadgeDisplay from '../components/BadgeDisplay'
import { Droplets, Award, TrendingUp, ToggleLeft, ToggleRight } from 'lucide-react'

const DONATION_FACTS = [
  { type: 'Whole Blood', emoji: '🔴', freq: 'Every 90 days (men) / 120 days (women)', detail: 'Body needs time to replenish red cells and iron.' },
  { type: 'Platelets',   emoji: '🟡', freq: 'Up to once every 7 days (max 24/year)',  detail: 'Platelets replenish much faster than red cells.' },
  { type: 'Plasma',      emoji: '🟢', freq: 'Once every 28 days',                     detail: 'Mostly water and proteins — body recovers quickly.' },
]

export default function DonorProfile() {
  const [donor,       setDonor]       = useState(null)
  const [eligibility, setEligibility] = useState(null)
  const [loading,     setLoading]     = useState(true)
  const [toggling,    setToggling]    = useState(false)

  useEffect(() => {
    Promise.all([donorAPI.me(), donorAPI.eligibility()])
      .then(([d, e]) => { setDonor(d.data); setEligibility(e.data) })
      .finally(() => setLoading(false))
  }, [])

  const toggleAvail = async () => {
    setToggling(true)
    await donorAPI.setAvailability(!donor.is_available)
    setDonor(d => ({ ...d, is_available: !d.is_available }))
    setToggling(false)
  }

  if (loading) return <div className="flex items-center justify-center h-64"><div className="spinner" /></div>
  if (!donor)  return <p className="text-center text-navy/50 mt-20">No donor profile found. Please complete registration.</p>

  return (
    <div className="max-w-3xl mx-auto space-y-6 animate-fade-in">
      {/* Header card */}
      <div className="card flex items-center gap-5">
        <div className="w-16 h-16 rounded-2xl bg-blood/10 flex items-center justify-center text-blood text-2xl font-bold">
          {donor.full_name[0]}
        </div>
        <div className="flex-1">
          <h1 className="font-display text-navy text-2xl">{donor.full_name}</h1>
          <div className="flex items-center gap-3 mt-1">
            <span className="badge-blood font-mono font-bold">{donor.blood_group}</span>
            <span className={donor.status === 'active' ? 'badge-green' : 'badge-gray'}>{donor.status}</span>
            <span className="badge-gold">Level {donor.verification_level}</span>
          </div>
        </div>
        <div className="text-right">
          <p className="font-display text-3xl text-navy">{donor.donation_count}</p>
          <p className="text-xs text-navy/50 uppercase tracking-wide">Donations</p>
        </div>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-4 gap-4">
        {[
          { label: 'Streak',      value: `🔥 ${donor.streak}`,               sub: 'consecutive' },
          { label: 'LifePoints',  value: `🪙 ${donor.lifepoints}`,            sub: 'earned' },
          { label: 'Response',    value: `${Math.round(donor.response_rate*100)}%`, sub: 'rate' },
          { label: 'Availability', value: null, sub: null, custom: true },
        ].map(({ label, value, sub, custom }) => (
          <div key={label} className="stat-card items-center text-center">
            <p className="stat-label mb-2">{label}</p>
            {custom ? (
              <button onClick={toggleAvail} disabled={toggling}
                className={`flex items-center gap-2 mx-auto text-sm font-medium transition-colors ${donor.is_available ? 'text-green-600' : 'text-gray-400'}`}>
                {donor.is_available ? <ToggleRight size={28} /> : <ToggleLeft size={28} />}
                {donor.is_available ? 'Available' : 'Unavailable'}
              </button>
            ) : (
              <>
                <p className="stat-value text-xl">{value}</p>
                <p className="text-xs text-navy/40">{sub}</p>
              </>
            )}
          </div>
        ))}
      </div>

      {/* Eligibility */}
      {eligibility && (
        <div className="card">
          <h2 className="font-display text-navy text-lg mb-4 flex items-center gap-2">
            <Droplets size={16} className="text-blood" /> Next Donation Eligibility
          </h2>
          <div className="grid grid-cols-3 gap-3">
            {Object.entries(eligibility).map(([type, info]) => (
              <div key={type} className={`p-3 rounded-xl border ${info.eligible ? 'bg-green-50 border-green-200' : 'bg-gray-50 border-gray-200'}`}>
                <p className="text-xs font-bold uppercase tracking-wide text-navy/60 mb-1">{type.replace('_',' ')}</p>
                <p className={`text-sm font-semibold ${info.eligible ? 'text-green-700' : 'text-navy'}`}>{info.message}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Badges */}
      {donor.badges?.length > 0 && (
        <div className="card">
          <h2 className="font-display text-navy text-lg mb-4 flex items-center gap-2">
            <Award size={16} className="text-gold" /> Badges
          </h2>
          <BadgeDisplay badges={donor.badges} showLocked={true} />
        </div>
      )}

      {/* Donation facts */}
      <div className="card">
        <h2 className="font-display text-navy text-lg mb-4 flex items-center gap-2">
          <TrendingUp size={16} className="text-navy" /> Donation Frequency Guide
        </h2>
        <div className="space-y-3">
          {DONATION_FACTS.map(f => (
            <div key={f.type} className="flex items-start gap-3 p-3 bg-surface-card rounded-lg">
              <span className="text-xl flex-shrink-0">{f.emoji}</span>
              <div>
                <p className="font-semibold text-sm text-navy">{f.type}</p>
                <p className="text-xs text-blood font-medium mt-0.5">{f.freq}</p>
                <p className="text-xs text-navy/50 mt-0.5">{f.detail}</p>
              </div>
            </div>
          ))}
          <p className="text-[10px] text-navy/40 text-center pt-1">
            Per NBTC guidelines. The blood bank will verify eligibility again on donation day.
          </p>
        </div>
      </div>
    </div>
  )
}