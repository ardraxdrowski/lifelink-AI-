import { useState, useEffect } from 'react'
import { requestAPI } from '../api/requests'
import RequestCard from '../components/RequestCard'
import MatchCard from '../components/MatchCard'
import { Filter, Plus } from 'lucide-react'

export default function RequestTracker() {
  const [requests, setRequests]  = useState([])
  const [selected, setSelected]  = useState(null)
  const [filter,   setFilter]    = useState('all')
  const [loading,  setLoading]   = useState(true)

  useEffect(() => {
    requestAPI.list({}).then(r => setRequests(r.data)).finally(() => setLoading(false))
  }, [])

  const filtered = filter === 'all' ? requests : requests.filter(r => r.status === filter)

  return (
    <div className="flex gap-5 h-[calc(100vh-120px)] animate-fade-in">
      {/* Left: request list */}
      <div className="w-96 flex flex-col gap-3">
        <div className="flex items-center gap-2">
          <h1 className="font-display text-navy text-xl flex-1">Requests</h1>
          <select value={filter} onChange={e => setFilter(e.target.value)} className="input w-36 text-xs">
            {['all','open','matching','confirmed','fulfilled'].map(s => (
              <option key={s} value={s}>{s.charAt(0).toUpperCase()+s.slice(1)}</option>
            ))}
          </select>
        </div>
        <div className="flex-1 overflow-y-auto space-y-2 pr-1">
          {loading ? <div className="flex justify-center py-10"><div className="spinner" /></div>
          : filtered.length === 0 ? <p className="text-center text-navy/40 text-sm py-10">No requests</p>
          : filtered.map(r => (
              <RequestCard key={r.id} request={r} onClick={() => setSelected(r)} />
            ))
          }
        </div>
      </div>

      {/* Right: request detail */}
      <div className="flex-1 card overflow-y-auto">
        {!selected ? (
          <div className="h-full flex items-center justify-center">
            <p className="text-navy/30 text-sm">Select a request to view details</p>
          </div>
        ) : (
          <div className="space-y-4 animate-fade-in">
            <div className="flex items-start justify-between">
              <div>
                <h2 className="font-display text-navy text-xl">{selected.blood_group} Request</h2>
                <p className="text-navy/50 text-sm">{selected.hospital_name} · {selected.hospital_city}</p>
              </div>
              <span className={`capitalize px-3 py-1 rounded-full text-xs font-bold border urgency-${selected.urgency}`}>
                {selected.urgency}
              </span>
            </div>
            <div className="grid grid-cols-3 gap-3 text-sm">
              {[['Status',selected.status],['Units',selected.units_needed],['Type',selected.donation_type?.replace('_',' ')]].map(([k,v])=>(
                <div key={k} className="bg-surface-card rounded-lg p-3">
                  <p className="text-[10px] text-navy/40 uppercase mb-0.5">{k}</p>
                  <p className="font-semibold text-navy capitalize">{v}</p>
                </div>
              ))}
            </div>
            {selected.matches?.length > 0 && (
              <div>
                <p className="font-semibold text-navy text-sm mb-2">Matched Donors ({selected.matches.length})</p>
                <div className="space-y-2">
                  {selected.matches.map(m => (
                    <MatchCard key={m.id} match={m} showActions={m.status === 'pending'}
                      onConfirm={match => requestAPI.confirm(selected.id, match.id).then(() => setSelected(s => ({...s, status:'confirmed'})))}
                      onDecline={match => requestAPI.decline(selected.id, match.id, 'coordinator_decline')} />
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}