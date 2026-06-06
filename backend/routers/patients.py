from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from database import get_db
from models.user import User
from models.patient import Patient
from schemas.patient import PatientCreateRequest, PatientUpdateRequest, PatientResponse
from middleware.auth import get_current_user, coordinator_or_admin, patient_only
from core.exceptions import NotFoundException, ConflictException, PermissionDeniedException
from core.roles import UserRole

router = APIRouter(prefix="/patients", tags=["patients"])


@router.post("/register", response_model=PatientResponse, status_code=201)
def register_patient(payload: PatientCreateRequest, db: Session = Depends(get_db),
                     current_user: User = Depends(get_current_user)):
    if current_user.role not in {UserRole.PATIENT, UserRole.COORDINATOR, UserRole.ADMIN}:
        raise PermissionDeniedException()
    if current_user.role == UserRole.PATIENT:
        if db.query(Patient).filter(Patient.user_id == current_user.id).first():
            raise ConflictException("Patient profile already exists")
    patient = Patient(user_id=current_user.id, **payload.model_dump())
    db.add(patient); db.commit(); db.refresh(patient); return patient


@router.get("/me",         response_model=PatientResponse)
def get_my_profile(db: Session = Depends(get_db), current_user: User = Depends(patient_only)):
    p = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not p: raise NotFoundException("Patient profile")
    return p


@router.patch("/me",       response_model=PatientResponse)
def update_my_profile(payload: PatientUpdateRequest, db: Session = Depends(get_db),
                      current_user: User = Depends(patient_only)):
    p = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not p: raise NotFoundException("Patient profile")
    for f, v in payload.model_dump(exclude_none=True).items(): setattr(p, f, v)
    db.commit(); db.refresh(p); return p


@router.get("/",           response_model=List[PatientResponse])
def list_patients(city: Optional[str] = None, blood_group: Optional[str] = None,
                  skip: int = 0, limit: int = 50,
                  db: Session = Depends(get_db), _: User = Depends(coordinator_or_admin)):
    q = db.query(Patient)
    if city:        q = q.filter(Patient.city.ilike(f"%{city}%"))
    if blood_group: q = q.filter(Patient.blood_group == blood_group.upper())
    return q.offset(skip).limit(limit).all()


@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient(patient_id: UUID, db: Session = Depends(get_db), _: User = Depends(coordinator_or_admin)):
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p: raise NotFoundException("Patient"); return p


@router.patch("/{patient_id}", response_model=PatientResponse)
def update_patient(patient_id: UUID, payload: PatientUpdateRequest,
                   db: Session = Depends(get_db), _: User = Depends(coordinator_or_admin)):
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p: raise NotFoundException("Patient")
    for f, v in payload.model_dump(exclude_none=True).items(): setattr(p, f, v)
    db.commit(); db.refresh(p); return p