import { Clock, MapPin, Droplets, AlertTriangle, ChevronRight } from 'lucide-react'

const URGENCY = {
  critical: { dot: 'bg-red-500',    text: 'text-red-600',    bg: 'bg-red-50 border-red-200',    label: 'Critical' },
  high:     { dot: 'bg-orange-400', text: 'text-orange-600', bg: 'bg-orange-50 border-orange-200', label: 'High' },
  medium:   { dot: 'bg-yellow-400', text: 'text-yellow-600', bg: 'bg-yellow-50 border-yellow-200', label: 'Medium' },
  low:      { dot: 'bg-green-400',  text: 'text-green-600',  bg: 'bg-green-50 border-green-200',  label: 'Low' },
}

const STATUS_BADGE = {
  open:      'status-open',
  matching:  'status-matching',
  confirmed: 'status-confirmed',
  fulfilled: 'status-fulfilled',
}

export default function RequestCard({ request, onClick }) {
  const u = URGENCY[request.urgency?.toLowerCase()] || URGENCY.medium

  return (
    <div onClick={onClick}
      className={`flex items-center gap-4 p-4 rounded-xl border ${u.bg} cursor-pointer hover:shadow-card transition-all duration-150 animate-slide-up`}>
      <div className={`w-3 h-3 rounded-full flex-shrink-0 ${u.dot} animate-pulse-blood`} />
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-0.5">
          <span className="font-semibold text-navy text-sm">{request.blood_group}</span>
          <span className={`text-xs font-bold uppercase ${u.text}`}>{u.label}</span>
        </div>
        <div className="flex items-center gap-3 text-xs text-navy/50">
          <span className="flex items-center gap-1"><MapPin size={10} />{request.hospital}</span>
          <span className="flex items-center gap-1"><Clock size={10} />
            {new Date(request.created_at).toLocaleTimeString('en-IN', {hour:'2-digit',minute:'2-digit'})}
          </span>
        </div>
      </div>
      <div className="flex items-center gap-2">
        <span className={STATUS_BADGE[request.status] || 'badge-gray'}>{request.status}</span>
        <ChevronRight size={14} className="text-navy/30" />
      </div>
    </div>
  )
}