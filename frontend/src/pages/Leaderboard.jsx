import { useState, useEffect } from 'react'
import { donorAPI } from '../api/donors'
import BadgeDisplay from '../components/BadgeDisplay'
import { Trophy, MapPin, Droplets } from 'lucide-react'

export default function Leaderboard() {
  const [donors,  setDonors]  = useState([])
  const [loading, setLoading] = useState(true)
  const [city,    setCity]    = useState('')

  useEffect(() => {
    donorAPI.list({ limit: 50 }).then(r => setDonors(r.data)).finally(() => setLoading(false))
  }, [])

  const sorted   = [...donors].sort((a, b) => b.donation_count - a.donation_count)
  const filtered = city ? sorted.filter(d => d.city.toLowerCase().includes(city.toLowerCase())) : sorted

  return (
    <div className="max-w-2xl mx-auto space-y-5 animate-fade-in">
      <div className="flex items-center gap-3">
        <Trophy size={22} className="text-gold" />
        <h1 className="font-display text-navy text-2xl flex-1">Blood Warriors Leaderboard</h1>
        <input value={city} onChange={e => setCity(e.target.value)}
          placeholder="Filter by city…" className="input w-40 text-sm" />
      </div>

      {loading ? <div className="flex justify-center py-10"><div className="spinner" /></div>
      : filtered.map((donor, i) => (
        <div key={donor.id} className={`card flex items-center gap-4 animate-slide-up ${i < 3 ? 'border-gold/30' : ''}`}
          style={{ animationDelay: `${i * 30}ms` }}>
          <div className={`w-9 h-9 rounded-full flex items-center justify-center text-sm font-bold flex-shrink-0
            ${i === 0 ? 'bg-yellow-400 text-white' : i === 1 ? 'bg-gray-300 text-white' : i === 2 ? 'bg-orange-400 text-white' : 'bg-navy-muted text-navy/40'}`}>
            {i < 3 ? ['🥇','🥈','🥉'][i] : i+1}
          </div>
          <div className="flex-1 min-w-0">
            <p className="font-semibold text-navy truncate">{donor.full_name}</p>
            <div className="flex items-center gap-2 mt-0.5">
              <span className="text-xs font-mono text-blood font-bold">{donor.blood_group}</span>
              <span className="flex items-center gap-0.5 text-xs text-navy/50"><MapPin size={10} />{donor.city}</span>
            </div>
            {donor.badges?.length > 0 && <div className="mt-1.5"><BadgeDisplay badges={donor.badges.slice(0,3)} /></div>}
          </div>
          <div className="text-right flex-shrink-0">
            <p className="font-display text-2xl text-navy">{donor.donation_count}</p>
            <p className="text-[10px] text-navy/40 uppercase flex items-center gap-1 justify-end">
              <Droplets size={9} />donations
            </p>
            <p className="text-xs text-gold font-semibold mt-0.5">🪙 {donor.lifepoints} pts</p>
          </div>
        </div>
      ))}
    </div>
  )
}