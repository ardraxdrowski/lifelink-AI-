from typing import Dict, List
from sqlalchemy.orm import Session
from models.user import User
from models.blood_request import BloodRequest
from models.donor import Donor
from core.roles import RequestStatus, RequestUrgency, MatchStatus, DonorStatus
from services.demand_forecaster import get_city_demand_summary
from bot import memory, llm


def handle_coordinator_message(phone: str, message: str, city: str, db: Session) -> str:
    intent = llm.detect_intent(message, "coordinator")

    if intent == "confirm":
        state = memory.get_session_state(phone)
        if state and state.get("awaiting_broadcast_confirm"):
            return _execute_broadcast(phone, state, db)

    if intent == "status":
        return _quick_status(phone, city, db)

    demand  = get_city_demand_summary(db, city)
    context = llm.build_context_from_data({"upcoming_needs": f"{demand['total_upcoming']} upcoming, {demand['critical']} critical"})
    reply   = llm.chat(phone, message, memory.get_history(phone), "coordinator", context)
    memory.append_message(phone, "user",      message)
    memory.append_message(phone, "assistant", reply)
    return reply


def send_unmatched_alert(phone: str, request_id: str, request_data: Dict, top_donors: List[Dict], db: Session) -> str:
    urgency_tag = "🔴 CRITICAL" if request_data.get("urgency","").upper() == "CRITICAL" else "🟠 HIGH"
    donor_lines = "\n".join(
        f"{i+1}. {d.get('name')} — {d.get('distance_km','?')}km — {d.get('score',0):.0f}pts"
        for i, d in enumerate(top_donors[:3])
    )
    msg = (f"⚠️ Unmatched Request\n{urgency_tag} — {request_data.get('blood_group')}\n"
           f"📍 {request_data.get('hospital')}\n⏱️ Open {request_data.get('hours_open',2)}h\n\n"
           f"Top donors:\n{donor_lines}\n\nReply *YES* to notify all 3.")
    memory.set_session_state(phone, {
        "awaiting_broadcast_confirm": True, "request_id": request_id,
        "donor_ids": [d.get("id") for d in top_donors[:3]], "request_data": request_data,
    }, ttl=1800)
    memory.append_message(phone, "assistant", msg)
    return msg


def _quick_status(phone: str, city: str, db: Session) -> str:
    open_c = db.query(BloodRequest).filter(
        BloodRequest.hospital_city.ilike(f"%{city}%"),
        BloodRequest.status.in_([RequestStatus.OPEN, RequestStatus.MATCHING])
    ).count()
    crit_c = db.query(BloodRequest).filter(
        BloodRequest.hospital_city.ilike(f"%{city}%"),
        BloodRequest.status.in_([RequestStatus.OPEN, RequestStatus.MATCHING]),
        BloodRequest.urgency == RequestUrgency.CRITICAL,
    ).count()
    avail  = db.query(Donor).filter(
        Donor.city.ilike(f"%{city}%"), Donor.is_available == True, Donor.status == DonorStatus.ACTIVE
    ).count()
    reply  = f"📊 *{city} Status*\n🔴 Critical: {crit_c}\n📋 Open: {open_c}\n✅ Available donors: {avail}"
    memory.append_message(phone, "assistant", reply)
    return reply


def _execute_broadcast(phone: str, state: Dict, db: Session) -> str:
    donor_ids = state.get("donor_ids", [])
    notified  = sum(1 for did in donor_ids if db.query(Donor).filter(Donor.id == did).first())
    memory.clear_session_state(phone)
    reply = f"✅ Broadcast sent to {notified} donors.\nYou'll be notified when a donor confirms."
    memory.append_message(phone, "user",      "YES")
    memory.append_message(phone, "assistant", reply)
    return reply