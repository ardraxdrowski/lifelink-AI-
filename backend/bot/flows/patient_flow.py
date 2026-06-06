from typing import Dict
from sqlalchemy.orm import Session
from models.patient import Patient
from models.user import User
from models.blood_request import BloodRequest
from models.match import Match
from core.roles import RequestStatus, MatchStatus
from bot import memory, llm


def get_patient_context(phone: str, db: Session) -> Dict:
    user    = db.query(User).filter(User.phone == phone).first()
    if not user: return {}
    patient = db.query(Patient).filter(Patient.user_id == user.id).first()
    if not patient: return {}

    active = (db.query(BloodRequest)
              .filter(BloodRequest.patient_id == patient.id,
                      BloodRequest.status.notin_([RequestStatus.FULFILLED, RequestStatus.CANCELLED, RequestStatus.EXPIRED]))
              .order_by(BloodRequest.created_at.desc()).first())

    ctx = {"patient": {
        "name": patient.full_name, "blood_group": patient.blood_group,
        "next_transfusion_date": patient.next_transfusion_date.isoformat() if patient.next_transfusion_date else None,
        "days_until": patient.days_until_transfusion, "hospital": patient.hospital_name,
    }}
    if active:
        confirmed = db.query(Match).filter(Match.request_id == active.id, Match.status == MatchStatus.CONFIRMED).first()
        ctx["active_request"] = {
            "blood_group": active.blood_group, "urgency": active.urgency.value,
            "status": active.status.value, "hospital": active.hospital_name,
            "needed_by": active.needed_by.isoformat() if active.needed_by else None,
            "donor_confirmed": confirmed is not None,
        }
    return ctx


def handle_patient_message(phone: str, message: str, db: Session) -> str:
    ctx   = get_patient_context(phone, db)
    reply = llm.chat(phone, message, memory.get_history(phone), "patient", llm.build_context_from_data(ctx))
    memory.append_message(phone, "user",      message)
    memory.append_message(phone, "assistant", reply)
    return reply


def send_transfusion_reminder(phone: str, patient_data: Dict) -> str:
    name  = patient_data.get("name", "there")
    days  = patient_data.get("days_until")
    due   = patient_data.get("next_transfusion_date")
    hosp  = patient_data.get("hospital", "your hospital")
    if days == 7:
        msg = f"Hi {name} 🌸\nYour transfusion is in *7 days* ({due}).\n📍 {hosp}\nDonor being arranged. Reply *STATUS* to check."
    elif days == 1:
        msg = f"Hi {name} 🌸\nReminder: Transfusion *tomorrow* ({due}).\n📍 {hosp}\nPlease arrive 30 min early 🙏"
    else:
        msg = f"Hi {name} 🌸\nTransfusion due in *{days} days* ({due}). Reply *STATUS* for details."
    memory.append_message(phone, "assistant", msg)
    return msg