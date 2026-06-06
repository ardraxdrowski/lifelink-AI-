from datetime import datetime
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from database import get_db
from models.user import User
from models.patient import Patient
from models.blood_request import BloodRequest
from models.match import Match
from schemas.request import BloodRequestCreate, BloodRequestUpdate, BloodRequestResponse
from middleware.auth import get_current_user, coordinator_or_admin
from middleware.audit_log import log_action, AuditAction
from services.matching_engine import run_matching
from core.exceptions import NotFoundException, PermissionDeniedException
from core.roles import RequestStatus, MatchStatus, UserRole
from uuid import UUID



router = APIRouter(prefix="/requests", tags=["requests"])


def _bg_match(request_id: UUID, db: Session):
 try:
    print("BACKGROUND MATCH STARTED", request_id)
    req = db.query(BloodRequest).filter(BloodRequest.id == request_id).first()
    print("Request found:", req is not None)
    if not req: return
    patient = db.query(Patient).filter(Patient.id == req.patient_id).first()
    print("Patient found:", patient is not None)
    matches = run_matching(db, req, patient.antigen_requirements if patient else None)
    if matches:
        req.status = RequestStatus.MATCHING; req.matched_at = datetime.utcnow()
    db.commit()
    print("Matches found:", len(matches))
 except Exception as e:
    print("BACKGROUND MATCH ERROR:", repr(e))

@router.post("/", response_model=BloodRequestResponse, status_code=201)
def create_request(payload: BloodRequestCreate, background_tasks: BackgroundTasks,
                   db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in {UserRole.COORDINATOR, UserRole.ADMIN, UserRole.PATIENT}:
        raise PermissionDeniedException()
    if not db.query(Patient).filter(Patient.id == payload.patient_id).first():
        raise NotFoundException("Patient")
    req = BloodRequest(patient_id=payload.patient_id, created_by=current_user.id,
                       **{k: v for k, v in payload.model_dump().items() if k != "patient_id"})
    db.add(req); db.commit(); db.refresh(req)
    #background_tasks.add_task(_bg_match, str(req.id), db)
    background_tasks.add_task(_bg_match, req.id, db)
    log_action(db, AuditAction.REQUEST_CREATED, user_id=current_user.id, entity="BloodRequest",
               entity_id=req.id, extra_data={"blood_group": payload.blood_group, "urgency": payload.urgency})
    return req


@router.get("/",            response_model=List[BloodRequestResponse])
def list_requests(status: Optional[str] = None, city: Optional[str] = None,
                  blood_group: Optional[str] = None, skip: int = 0, limit: int = 50,
                  db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(BloodRequest)
    if current_user.role == UserRole.PATIENT:
        patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
        if patient: q = q.filter(BloodRequest.patient_id == patient.id)
    if status:      q = q.filter(BloodRequest.status == status)
    if city:        q = q.filter(BloodRequest.hospital_city.ilike(f"%{city}%"))
    if blood_group: q = q.filter(BloodRequest.blood_group == blood_group.upper())
    return q.order_by(BloodRequest.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{request_id}", response_model=BloodRequestResponse)
def get_request(request_id: UUID, db: Session = Depends(get_db), _=Depends(get_current_user)):
    req = db.query(BloodRequest).filter(BloodRequest.id == request_id).first()
    if not req: raise NotFoundException("Blood request"); return req


@router.patch("/{request_id}", response_model=BloodRequestResponse)
def update_request(request_id: UUID, payload: BloodRequestUpdate,
                   db: Session = Depends(get_db), current_user: User = Depends(coordinator_or_admin)):
    req = db.query(BloodRequest).filter(BloodRequest.id == request_id).first()
    if not req: raise NotFoundException("Blood request")
    for f, v in payload.model_dump(exclude_none=True).items(): setattr(req, f, v)
    if payload.status == RequestStatus.FULFILLED:
        req.fulfilled_at = datetime.utcnow()
        log_action(db, AuditAction.REQUEST_FULFILLED, user_id=current_user.id,
                   entity="BloodRequest", entity_id=str(request_id))
    db.commit(); db.refresh(req); return req


@router.post("/{request_id}/escalate")
def escalate(request_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(coordinator_or_admin)):
    req = db.query(BloodRequest).filter(BloodRequest.id == request_id).first()
    if not req: raise NotFoundException("Blood request")
    req.escalation_count += 1; req.escalated_at = datetime.utcnow(); req.status = RequestStatus.OPEN
    db.query(Match).filter(Match.request_id == request_id, Match.status == MatchStatus.PENDING).delete()
    db.commit()
    log_action(db, AuditAction.REQUEST_ESCALATED, user_id=current_user.id,
               entity_id=str(request_id), extra_data={"escalation_count": req.escalation_count})
    return {"message": "Request escalated. Re-matching in progress."}