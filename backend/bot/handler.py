from typing import Dict, Optional, Tuple
from sqlalchemy.orm import Session
from models.user import User
from models.donor import Donor
from models.patient import Patient
from core.roles import UserRole
from bot import memory, llm
from bot.flows import donor_flow, patient_flow, coordinator_flow


def _identify_user(phone: str, db: Session) -> Tuple[Optional[User], str, Dict]:
    cached = memory.get_user_meta(phone)
    if cached:
        return None, cached.get("role", "unknown"), cached

    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        return None, "unknown", {}

    profile: Dict = {"role": user.role.value, "user_id": str(user.id)}
    if user.role == UserRole.DONOR:
        donor = db.query(Donor).filter(Donor.user_id == user.id).first()
        if donor:
            profile.update({"name": donor.full_name, "blood_group": donor.blood_group,
                            "city": donor.city, "status": donor.status.value})
    elif user.role == UserRole.PATIENT:
        patient = db.query(Patient).filter(Patient.user_id == user.id).first()
        if patient:
            profile.update({"name": patient.full_name, "city": patient.city,
                            "blood_group": patient.blood_group, "hospital": patient.hospital_name})
    elif user.role in (UserRole.COORDINATOR, UserRole.ADMIN):
        profile.update({"name": user.email.split("@")[0], "city": "Kozhikode"})

    memory.set_user_meta(phone, profile)
    return user, user.role.value, profile


def handle_incoming_message(phone: str, message: str, db: Session, source: str = "web") -> Dict:
    message = message.strip()
    if not message:
        return {"reply": "Hi! I'm Rakshak, your LifeLink AI assistant. How can I help?", "role": "unknown", "phone": phone}

    _, role, profile = _identify_user(phone, db)

    if role == UserRole.DONOR.value:
        reply = donor_flow.handle_donor_message(phone, message, db)
    elif role == UserRole.PATIENT.value:
        reply = patient_flow.handle_patient_message(phone, message, db)
    elif role in (UserRole.COORDINATOR.value, UserRole.ADMIN.value):
        reply = coordinator_flow.handle_coordinator_message(phone, message, profile.get("city", "Kozhikode"), db)
    else:
        reply = _onboard(phone, message)

    return {"reply": reply, "role": role, "phone": phone}


def _onboard(phone: str, message: str) -> str:
    history = memory.get_history(phone)
    if not history:
        welcome = ("Namaste! 🙏 I'm *Rakshak*, your LifeLink AI assistant.\n\n"
                   "LifeLink connects blood donors with Thalassemia patients across India.\n\n"
                   "Are you a:\n1️⃣ Blood Donor\n2️⃣ Patient / Caregiver\n3️⃣ Hospital Coordinator\n\nReply 1, 2, or 3.")
        memory.append_message(phone, "assistant", welcome)
        return welcome
    reply = llm.chat(phone, message, history, "unknown")
    memory.append_message(phone, "user",      message)
    memory.append_message(phone, "assistant", reply)
    return reply