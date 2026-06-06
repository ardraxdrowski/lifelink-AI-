from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from database import get_db
from models.user import User
from models.donor import Donor
from models.patient import Patient
from models.blood_request import BloodRequest
from models.donation_history import AuditLog
from middleware.auth import coordinator_or_admin, admin_only
from middleware.audit_log import log_action, AuditAction
from services.demand_forecaster import get_city_demand_summary, get_national_demand_heatmap
from core.roles import RequestStatus, DonorStatus

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/coordinator")
def coordinator_dashboard(city: str = Query(...), db: Session = Depends(get_db),
                          _: User = Depends(coordinator_or_admin)):
    stats = {
        "open_requests":      db.query(BloodRequest).filter(BloodRequest.hospital_city.ilike(f"%{city}%"), BloodRequest.status.in_([RequestStatus.OPEN, RequestStatus.MATCHING])).count(),
        "critical_requests":  db.query(BloodRequest).filter(BloodRequest.hospital_city.ilike(f"%{city}%"), BloodRequest.status.in_([RequestStatus.OPEN, RequestStatus.MATCHING]), BloodRequest.urgency == "critical").count(),
        "confirmed_requests": db.query(BloodRequest).filter(BloodRequest.hospital_city.ilike(f"%{city}%"), BloodRequest.status == RequestStatus.CONFIRMED).count(),
        "active_donors":      db.query(Donor).filter(Donor.city.ilike(f"%{city}%"), Donor.is_available == True, Donor.status == DonorStatus.ACTIVE).count(),
    }
    recent  = db.query(BloodRequest).filter(BloodRequest.hospital_city.ilike(f"%{city}%")).order_by(BloodRequest.created_at.desc()).limit(10).all()
    map_don = db.query(Donor).filter(Donor.city.ilike(f"%{city}%"), Donor.latitude.isnot(None)).limit(100).all()
    return {
        "stats": stats,
        "demand_forecast": get_city_demand_summary(db, city=city),
        "recent_requests": [{"id": str(r.id), "blood_group": r.blood_group, "urgency": r.urgency,
                              "status": r.status, "hospital": r.hospital_name, "created_at": r.created_at.isoformat()} for r in recent],
        "donors_map":      [{"id": str(d.id), "name": d.full_name, "blood_group": d.blood_group,
                              "lat": d.latitude, "lng": d.longitude, "available": d.is_available, "status": d.status} for d in map_don],
    }


@router.get("/admin")
def admin_dashboard(db: Session = Depends(get_db), current_user: User = Depends(admin_only)):
    total    = db.query(BloodRequest).count()
    fulfilled= db.query(BloodRequest).filter(BloodRequest.status == RequestStatus.FULFILLED).count()
    log_action(db, AuditAction.AUDIT_LOG_VIEWED, user_id=current_user.id, extra_data={"view": "admin_dashboard"})
    return {
        "stats": {
            "total_donors":   db.query(Donor).count(),
            "active_donors":  db.query(Donor).filter(Donor.status == DonorStatus.ACTIVE).count(),
            "total_patients": db.query(Patient).count(),
            "open_requests":  db.query(BloodRequest).filter(BloodRequest.status.in_([RequestStatus.OPEN, RequestStatus.MATCHING])).count(),
            "match_rate_pct": round(fulfilled / total * 100, 1) if total else 0,
        },
        "national_heatmap": get_national_demand_heatmap(db),
    }


@router.get("/audit-logs")
def get_audit_logs(skip: int = 0, limit: int = 50, action: Optional[str] = None,
                   db: Session = Depends(get_db), current_user: User = Depends(admin_only)):
    log_action(db, AuditAction.AUDIT_LOG_VIEWED, user_id=current_user.id)
    q = db.query(AuditLog)
    if action: q = q.filter(AuditLog.action == action.upper())
    logs = q.order_by(AuditLog.timestamp.desc()).offset(skip).limit(limit).all()
    return [{"id": str(l.id), "action": l.action, "user_id": str(l.user_id) if l.user_id else None,
             "entity": l.entity, "ip_address": l.ip_address, "status": l.status,
             "timestamp": l.timestamp.isoformat(), "metadata": l.extra_data} for l in logs]