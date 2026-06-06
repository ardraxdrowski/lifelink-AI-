import { useState, useEffect } from 'react'
import { patientAPI } from '../api/patients'
import { requestAPI } from '../api/requests'
import { Calendar, Droplets, CheckCircle, Clock, AlertCircle } from 'lucide-react'

const STATUS_STEPS = ['open', 'matching', 'notified', 'confirmed', 'fulfilled']

export default function PatientView() {
  const [patient,  setPatient]  = useState(null)
  const [requests, setRequests] = useState([])
  const [loading,  setLoading]  = useState(true)

  useEffect(() => {
    Promise.all([patientAPI.me(), requestAPI.list({})])
      .then(([p, r]) => { setPatient(p.data); setRequests(r.data) })
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="flex items-center justify-center h-64"><div className="spinner" /></div>
  if (!patient) return <p className="text-center text-navy/50 mt-20">No patient profile found.</p>

  const activeRequest = requests.find(r => !['fulfilled','cancelled','expired'].includes(r.status))
  const daysUntil     = patient.days_until_transfusion
  const urgencyColor  = daysUntil !== null && daysUntil <= 3 ? 'text-red-600 bg-red-50' :
                        daysUntil !== null && daysUntil <= 7 ? 'text-orange-600 bg-orange-50' : 'text-green-700 bg-green-50'

  return (
    <div className="max-w-2xl mx-auto space-y-5 animate-fade-in">
      {/* Greeting */}
      <div className="card bg-navy text-white">
        <p className="text-white/60 text-sm mb-1">Hello,</p>
        <h1 className="font-display text-2xl">{patient.full_name} 🌸</h1>
        {patient.next_transfusion_date && (
          <div className={`inline-flex items-center gap-2 mt-3 px-4 py-2 rounded-xl text-sm font-semibold ${urgencyColor}`}>
            <Calendar size={14} />
            Next transfusion: {new Date(patient.next_transfusion_date).toLocaleDateString('en-IN', { day: 'numeric', month: 'long' })}
            {daysUntil !== null && ` (${daysUntil <= 0 ? 'Today!' : `${daysUntil} days`})`}
          </div>
        )}
      </div>

      {/* Active request status */}
      {activeRequest && (
        <div className="card">
          <h2 className="font-display text-navy text-lg mb-4">Current Request Status</h2>
          <div className="flex items-center gap-1 mb-4">
            {STATUS_STEPS.map((step, i) => {
              const idx = STATUS_STEPS.indexOf(activeRequest.status)
              return (
                <div key={step} className="flex-1 flex flex-col items-center gap-1">
                  <div className={`w-6 h-6 rounded-full flex items-center justify-center text-[10px] font-bold
                    ${i <= idx ? 'bg-blood text-white' : 'bg-gray-100 text-gray-400'}`}>
                    {i < idx ? '✓' : i + 1}
                  </div>
                  <p className={`text-[9px] uppercase tracking-wide text-center ${i <= idx ? 'text-blood font-semibold' : 'text-gray-400'}`}>
                    {step}
                  </p>
                  {i < STATUS_STEPS.length - 1 && (
                    <div className={`absolute h-0.5 w-full ${i < idx ? 'bg-blood' : 'bg-gray-100'}`} />
                  )}
                </div>
              )
            })}
          </div>
          <div className="bg-surface-card rounded-lg p-3 text-sm">
            <p className="font-medium text-navy">{activeRequest.blood_group} — {activeRequest.hospital_name}</p>
            <p className="text-navy/50 text-xs mt-0.5">
              {activeRequest.needed_by ? `Needed by: ${new Date(activeRequest.needed_by).toLocaleDateString('en-IN')}` : 'ASAP'}
            </p>
          </div>
        </div>
      )}

      {/* Patient info */}
      <div className="card">
        <h2 className="font-display text-navy text-lg mb-3">My Details</h2>
        <div className="grid grid-cols-2 gap-3 text-sm">
          {[
            ['Blood Group',  patient.blood_group],
            ['Hospital',     patient.hospital_name || '—'],
            ['Cycle',        `Every ${patient.transfusion_cycle_days} days`],
            ['Last Transfusion', patient.last_transfusion_date ? new Date(patient.last_transfusion_date).toLocaleDateString('en-IN') : '—'],
          ].map(([label, value]) => (
            <div key={label} className="bg-surface-card rounded-lg p-3">
              <p className="text-[10px] uppercase tracking-wide text-navy/40 mb-0.5">{label}</p>
              <p className="font-semibold text-navy">{value}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}