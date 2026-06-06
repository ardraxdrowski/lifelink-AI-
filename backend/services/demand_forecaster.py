from datetime import date, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from models.patient import Patient
from models.blood_request import BloodRequest
from core.roles import RequestStatus

PRE_RECRUIT_DAYS = 10


def get_upcoming_transfusion_needs(
    db: Session, city: Optional[str] = None, days_ahead: int = 14
) -> List[Dict[str, Any]]:
    query = db.query(Patient)
    if city:
        query = query.filter(Patient.city.ilike(f"%{city}%"))

    today    = date.today()
    schedule = []

    for patient in query.all():
        if not patient.last_transfusion_date or not patient.transfusion_cycle_days:
            continue
        next_date  = patient.last_transfusion_date + timedelta(days=patient.transfusion_cycle_days)
        days_until = (next_date - today).days
        if days_until > days_ahead:
            continue

        urgency = ("CRITICAL" if days_until <= 3 else
                   "HIGH"     if days_until <= 7 else
                   "MEDIUM"   if days_until <= 14 else "LOW")

        existing = db.query(BloodRequest).filter(
            BloodRequest.patient_id == patient.id,
            BloodRequest.status.notin_([
                RequestStatus.FULFILLED, RequestStatus.CANCELLED, RequestStatus.EXPIRED
            ]),
        ).first()

        schedule.append({
            "patient_id":      str(patient.id),
            "patient_name":    patient.full_name,
            "blood_group":     patient.blood_group,
            "city":            patient.city,
            "hospital_name":   patient.hospital_name,
            "next_due_date":   next_date.isoformat(),
            "days_until":      days_until,
            "urgency":         urgency,
            "pre_recruit_now": days_until <= PRE_RECRUIT_DAYS,
            "overdue":         days_until < 0,
            "request_exists":  existing is not None,
            "request_id":      str(existing.id) if existing else None,
            "request_status":  existing.status  if existing else None,
        })

    urgency_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    schedule.sort(key=lambda x: (not x["overdue"], urgency_order.get(x["urgency"], 9), x["days_until"]))
    return schedule


def get_city_demand_summary(db: Session, city: str) -> Dict[str, Any]:
    needs = get_upcoming_transfusion_needs(db, city=city, days_ahead=14)
    bg_breakdown: Dict[str, int] = {}
    for n in needs:
        bg_breakdown[n["blood_group"]] = bg_breakdown.get(n["blood_group"], 0) + 1
    return {
        "city": city,
        "total_upcoming": len(needs),
        "critical": sum(1 for n in needs if n["urgency"] == "CRITICAL"),
        "high":     sum(1 for n in needs if n["urgency"] == "HIGH"),
        "medium":   sum(1 for n in needs if n["urgency"] == "MEDIUM"),
        "overdue":  sum(1 for n in needs if n["overdue"]),
        "pre_recruit_ready": sum(1 for n in needs if n["pre_recruit_now"]),
        "blood_group_breakdown": bg_breakdown,
        "schedule": needs,
    }


def get_national_demand_heatmap(db: Session) -> List[Dict[str, Any]]:
    today    = date.today()
    city_map: Dict[str, Dict] = {}
    for patient in db.query(Patient).all():
        city = patient.city
        if city not in city_map:
            city_map[city] = {"city": city, "state": patient.state,
                              "total_patients": 0, "critical": 0, "high": 0, "blood_groups": {}}
        city_map[city]["total_patients"] += 1
        if patient.last_transfusion_date and patient.transfusion_cycle_days:
            next_date  = patient.last_transfusion_date + timedelta(days=patient.transfusion_cycle_days)
            days_until = (next_date - today).days
            if days_until <= 3:   city_map[city]["critical"] += 1
            elif days_until <= 7: city_map[city]["high"]     += 1
        bg = patient.blood_group
        city_map[city]["blood_groups"][bg] = city_map[city]["blood_groups"].get(bg, 0) + 1
    return list(city_map.values())