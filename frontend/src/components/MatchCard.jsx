import { MapPin, Star, Clock, CheckCircle, XCircle } from 'lucide-react'

const LEVEL_BADGES = { 1: { label: 'Self-Declared', cls: 'badge-gray' }, 2: { label: 'Verified', cls: 'badge-green' }, 3: { label: '⭐ Donation Verified', cls: 'badge-gold' } }

export default function MatchCard({ match, onConfirm, onDecline, showActions = false }) {
  const { donor, score, distance_km, status } = match
  const level = LEVEL_BADGES[donor?.verification_level] || LEVEL_BADGES[1]
  const scoreColor = score >= 80 ? 'text-green-600' : score >= 60 ? 'text-yellow-600' : 'text-red-500'

  return (
    <div className="card flex items-center gap-4 animate-slide-up">
      <div className="w-10 h-10 rounded-full bg-blood/10 flex items-center justify-center text-blood font-bold text-sm uppercase flex-shrink-0">
        {donor?.full_name?.[0] ?? 'D'}
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-0.5">
          <p className="font-semibold text-navy text-sm truncate">{donor?.full_name}</p>
          <span className={level.cls}>{level.label}</span>
        </div>
        <div className="flex items-center gap-3 text-xs text-navy/50">
          <span className="font-mono font-bold text-navy">{donor?.blood_group}</span>
          {distance_km && <span className="flex items-center gap-1"><MapPin size={10} />{distance_km.toFixed(1)}km</span>}
          <span className="flex items-center gap-1"><Star size={10} />{Math.round(donor?.response_rate * 100)}% response</span>
        </div>
      </div>
      <div className="flex items-center gap-2">
        <div className="text-right">
          <p className={`font-display text-xl font-bold ${scoreColor}`}>{score?.toFixed(0)}</p>
          <p className="text-[10px] text-navy/40 uppercase">score</p>
        </div>
        {showActions && status === 'pending' && (
          <div className="flex gap-1 ml-2">
            <button onClick={() => onConfirm?.(match)} className="p-1.5 rounded-lg bg-green-50 hover:bg-green-100 text-green-600 transition-colors">
              <CheckCircle size={16} />
            </button>
            <button onClick={() => onDecline?.(match)} className="p-1.5 rounded-lg bg-red-50 hover:bg-red-100 text-red-500 transition-colors">
              <XCircle size={16} />
            </button>
          </div>
        )}
      </div>
    </div>
  )
}