import { MapContainer, TileLayer, Marker, Popup, CircleMarker } from 'react-leaflet'
import L from 'leaflet'
 
// fix leaflet default icon issue with bundlers
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
  iconUrl:       'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
  shadowUrl:     'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
})
 
const KOZHIKODE = [11.2588, 75.7804]
 
function DonorMarker({ donor }) {
  const color = donor.available
    ? (donor.status === 'active' ? '#16a34a' : '#ca8a04')
    : '#94a3b8'
 
  return (
    <CircleMarker
      center={[donor.lat, donor.lng]}
      radius={7}
      pathOptions={{
        color: 'white', weight: 2,
        fillColor: color, fillOpacity: 0.9
      }}
    >
      <Popup>
        <div className="min-w-[140px] p-1">
          <p className="font-semibold text-sm text-navy">{donor.name}</p>
          <p className="text-xs text-navy/60 mt-0.5">{donor.blood_group}</p>
          <span className={`inline-block mt-1.5 text-[10px] font-medium px-2 py-0.5 rounded-full
            ${donor.available ? 'bg-green-50 text-green-700' : 'bg-gray-100 text-gray-500'}`}>
            {donor.available ? 'Available' : 'Unavailable'}
          </span>
        </div>
      </Popup>
    </CircleMarker>
  )
}
 
function RequestMarker({ request }) {
  const color = request.urgency === 'critical' ? '#B22234'
              : request.urgency === 'high'     ? '#ea580c'
              : '#ca8a04'
 
  const icon = L.divIcon({
    html: `<div style="
      background:${color};color:white;
      width:28px;height:28px;border-radius:50% 50% 50% 0;
      transform:rotate(-45deg);display:flex;align-items:center;
      justify-content:center;border:2px solid white;
      box-shadow:0 2px 8px rgba(0,0,0,0.25);font-size:9px;font-weight:700
    "><span style="transform:rotate(45deg)">${request.blood_group || '?'}</span></div>`,
    className: '',
    iconSize:   [28, 28],
    iconAnchor: [14, 28],
  })
 
  return (
    <Marker position={KOZHIKODE} icon={icon}>
      <Popup>
        <div className="min-w-[160px] p-1">
          <div className="flex items-center gap-1.5 mb-1">
            <span className="w-2 h-2 rounded-full" style={{ background: color }} />
            <p className="font-semibold text-sm text-navy capitalize">{request.urgency}</p>
          </div>
          <p className="text-xs text-navy/60">{request.blood_group} needed</p>
          <p className="text-xs text-navy/60 mt-0.5">{request.hospital}</p>
          <span className="inline-block mt-1.5 text-[10px] capitalize font-medium px-2 py-0.5 rounded-full bg-blood-muted text-blood">
            {request.status}
          </span>
        </div>
      </Popup>
    </Marker>
  )
}
 
export default function LiveMap({ donors = [], requests = [] }) {
  return (
    <MapContainer
      center={KOZHIKODE}
      zoom={12}
      style={{ height: '320px', width: '100%' }}
      className="rounded-b-xl"
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {donors.filter(d => d.lat && d.lng).map(d => (
        <DonorMarker key={d.id} donor={d} />
      ))}
      {requests.slice(0, 5).map((r, i) => (
        <RequestMarker key={r.id || i} request={r} />
      ))}
    </MapContainer>
  )
}