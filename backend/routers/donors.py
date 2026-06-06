from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from database import get_db
from models.user import User
from models.donor import Donor
from schemas.donor import DonorCreateRequest, DonorUpdateRequest, DonorResponse, QuestionnairePayload
from middleware.auth import get_current_user, donor_only, coordinator_or_admin
from middleware.audit_log import log_action, AuditAction
from services.verification import process_questionnaire
from services.matching_engine import check_donor_eligibility
from core.exceptions import NotFoundException, ConflictException
from core.roles import UserRole

router = APIRouter(prefix="/donors", tags=["donors"])


@router.post("/register", response_model=DonorResponse, status_code=201)
def register_donor(payload: DonorCreateRequest, request: Request,
                   db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.DONOR:
        from core.exceptions import PermissionDeniedException
        raise PermissionDeniedException()
    if db.query(Donor).filter(Donor.user_id == current_user.id).first():
        raise ConflictException("Donor profile already exists")
    import random, string
    donor = Donor(user_id=current_user.id, **payload.model_dump(),
                  referral_code="".join(random.choices(string.ascii_uppercase + string.digits, k=8)))
    db.add(donor); db.commit(); db.refresh(donor)
    log_action(db, AuditAction.DONOR_REGISTERED, user_id=current_user.id,
               entity="Donor", entity_id=str(donor.id), ip_address=request.client.host)
    return donor


@router.post("/questionnaire", response_model=dict)
def submit_questionnaire(payload: QuestionnairePayload, request: Request,
                         db: Session = Depends(get_db), current_user: User = Depends(donor_only)):
    donor = db.query(Donor).filter(Donor.user_id == current_user.id).first()
    if not donor: raise NotFoundException("Donor profile")
    status, reason, until = process_questionnaire(payload, donor, db, ip_address=request.client.host)
    log_action(db, AuditAction.DONOR_QUESTIONNAIRE, user_id=current_user.id,
               entity="Donor", entity_id=donor.id, ip_address=request.client.host,
               extra_data={"result_status": status})
    if status.value == "active":
        return {"status": "active", "message": "You are approved as an active donor. Welcome to LifeLink!"}
    elif status.value == "temporarily_deferred":
        return {"status": "temporarily_deferred", "deferral_reason": reason.value if reason else None,
                "deferral_until": until.isoformat() if until else None,
                "message": f"Temporarily deferred until {until}. We'll notify you when eligible."}
    return {"status": "permanently_ineligible",
            "message": "Based on your declaration, you are not eligible to donate. Thank you for your honesty."}


@router.get("/me",           response_model=DonorResponse)
def get_my_profile(db: Session = Depends(get_db), current_user: User = Depends(donor_only)):
    donor = db.query(Donor).filter(Donor.user_id == current_user.id).first()
    if not donor: raise NotFoundException("Donor profile")
    return donor


@router.patch("/me",         response_model=DonorResponse)
def update_my_profile(payload: DonorUpdateRequest, db: Session = Depends(get_db),
                      current_user: User = Depends(donor_only)):
    donor = db.query(Donor).filter(Donor.user_id == current_user.id).first()
    if not donor: raise NotFoundException("Donor profile")
    for f, v in payload.model_dump(exclude_none=True).items(): setattr(donor, f, v)
    db.commit(); db.refresh(donor); return donor


@router.get("/me/eligibility")
def get_eligibility(db: Session = Depends(get_db), current_user: User = Depends(donor_only)):
    donor = db.query(Donor).filter(Donor.user_id == current_user.id).first()
    if not donor: raise NotFoundException("Donor profile")
    return check_donor_eligibility(donor)


@router.patch("/me/availability")
def set_availability(is_available: bool, request: Request, db: Session = Depends(get_db),
                     current_user: User = Depends(donor_only)):
    donor = db.query(Donor).filter(Donor.user_id == current_user.id).first()
    if not donor: raise NotFoundException("Donor profile")
    donor.is_available = is_available; db.commit()
    log_action(db, AuditAction.DONOR_AVAILABILITY_SET, user_id=current_user.id,
               ip_address=request.client.host, extra_data={"is_available": is_available})
    return {"message": f"Availability set to {'available' if is_available else 'unavailable'}"}


@router.get("/", response_model=List[DonorResponse])
def list_donors(city: Optional[str] = None, blood_group: Optional[str] = None,
                available_only: bool = False, skip: int = 0, limit: int = 50,
                db: Session = Depends(get_db), _: User = Depends(coordinator_or_admin)):
    q = db.query(Donor)
    if city:           q = q.filter(Donor.city.ilike(f"%{city}%"))
    if blood_group:    q = q.filter(Donor.blood_group == blood_group.upper())
    if available_only: q = q.filter(Donor.is_available == True)
    return q.offset(skip).limit(limit).all()


@router.get("/{donor_id}", response_model=DonorResponse)
def get_donor(donor_id: UUID, db: Session = Depends(get_db), _: User = Depends(coordinator_or_admin)):
    donor = db.query(Donor).filter(Donor.id == donor_id).first()
    if not donor: raise NotFoundException("Donor")
    return donor