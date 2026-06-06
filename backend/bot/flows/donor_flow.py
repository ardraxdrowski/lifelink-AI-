from typing import Dict, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from models.donor import Donor
from models.user import User
from models.blood_request import BloodRequest
from models.match import Match
from core.roles import MatchStatus, RequestStatus
from services.matching_engine import check_donor_eligibility
from bot import memory, llm


def get_donor_context(phone: str, db: Session) -> Dict:
    user  = db.query(User).filter(User.phone == phone).first()
    if not user: return {}
    donor = db.query(Donor).filter(Donor.user_id == user.id).first()
    if not donor: return {}

    pending = (db.query(Match).join(BloodRequest)
               .filter(Match.donor_id == donor.id, Match.status == MatchStatus.NOTIFIED)
               .order_by(Match.created_at.desc()).first())

    ctx: Dict = {
        "donor": {
            "name": donor.full_name, "blood_group": donor.blood_group,
            "donation_count": donor.donation_count, "status": donor.status.value,
            "is_available": donor.is_available, "streak": donor.streak,
        },
        "eligibility": check_donor_eligibility(donor),
    }
    if pending:
        req = pending.request
        ctx["pending_match"] = {
            "match_id": str(pending.id), "request_id": str(req.id),
            "blood_group": req.blood_group, "hospital": req.hospital_name,
            "city": req.hospital_city, "urgency": req.urgency.value,
            "needed_by": req.needed_by.isoformat() if req.needed_by else None,
            "score": pending.score, "distance_km": pending.distance_km,
        }
    return ctx


def handle_donor_message(phone: str, message: str, db: Session) -> str:
    intent = llm.detect_intent(message, "donor")
    if intent in ("confirm", "decline"):
        state = memory.get_session_state(phone)
        if state and state.get("awaiting_match_response"):
            return _handle_match_response(phone, intent, state, db)

    ctx    = get_donor_context(phone, db)
    reply  = llm.chat(phone, message, memory.get_history(phone), "donor", llm.build_context_from_data(ctx))
    memory.append_message(phone, "user",      message)
    memory.append_message(phone, "assistant", reply)
    return reply


def notify_donor_of_request(phone: str, match_id: str, request_data: Dict, db: Session) -> str:
    urgency_tag = "🔴 CRITICAL" if request_data.get("urgency","").upper() == "CRITICAL" else \
                  "🟠 HIGH"     if request_data.get("urgency","").upper() == "HIGH"     else "🟡 MEDIUM"
    dist = request_data.get("distance_km")
    msg = (f"Hi {request_data.get('donor_name','there')}! 🙏\n\n"
           f"{urgency_tag} blood request — {request_data.get('blood_group')} needed\n"
           f"📍 {request_data.get('hospital')}, {request_data.get('city')}"
           f"{f' ({dist:.1f}km)' if dist else ''}\n"
           f"📅 Needed by: {request_data.get('needed_by','ASAP')}\n\n"
           f"Can you donate? Reply *YES* to confirm or *NO* to decline.")
    memory.set_session_state(phone, {"awaiting_match_response": True, "match_id": match_id, "request": request_data}, ttl=3600)
    memory.append_message(phone, "assistant", msg)
    return msg


def _handle_match_response(phone: str, intent: str, state: Dict, db: Session) -> str:
    match_id = state.get("match_id")
    req_data = state.get("request", {})
    match    = db.query(Match).filter(Match.id == match_id).first()

    if intent == "confirm":
        if match:
            match.status = MatchStatus.CONFIRMED; match.confirmed_at = datetime.utcnow()
            req = db.query(BloodRequest).filter(BloodRequest.id == match.request_id).first()
            if req: req.status = RequestStatus.CONFIRMED
            db.commit()
        reply = (f"Thank you so much! 🙏❤️\n\n📍 {req_data.get('hospital')}\n"
                 f"📅 {req_data.get('needed_by','Soon')}\n\nWe'll send a reminder. Every drop counts.")
    else:
        if match:
            match.status = MatchStatus.DECLINED; match.responded_at = datetime.utcnow(); db.commit()
        reply = "No worries! We'll contact other donors. Thank you for letting us know quickly 🙏"

    memory.clear_session_state(phone)
    memory.append_message(phone, "user",      "YES" if intent == "confirm" else "NO")
    memory.append_message(phone, "assistant", reply)
    return reply