from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from core.roles import RequestStatus, RequestUrgency, DonationType


class BloodRequestCreate(BaseModel):
    patient_id:    UUID
    blood_group:   str
    donation_type: DonationType = DonationType.WHOLE_BLOOD
    units_needed:  int = 1
    urgency:       RequestUrgency = RequestUrgency.MEDIUM
    hospital_name: str
    hospital_city: str
    hospital_lat:  Optional[float] = None
    hospital_lng:  Optional[float] = None
    needed_by:     Optional[datetime] = None
    notes:         Optional[str] = None

    @field_validator("blood_group")
    @classmethod
    def valid_blood_group(cls, v):
        valid = {"A+","A-","B+","B-","AB+","AB-","O+","O-"}
        if v.upper() not in valid: raise ValueError("Invalid blood group")
        return v.upper()


class BloodRequestUpdate(BaseModel):
    urgency:   Optional[RequestUrgency] = None
    needed_by: Optional[datetime] = None
    notes:     Optional[str] = None
    status:    Optional[RequestStatus] = None


class MatchResponse(BaseModel):
    id:           UUID
    donor_id:     UUID
    score:        float
    distance_km:  Optional[float]
    status:       str
    notified_at:  Optional[datetime]
    confirmed_at: Optional[datetime]

    class Config:
        from_attributes = True


class BloodRequestResponse(BaseModel):
    id:               UUID
    patient_id:       UUID
    blood_group:      str
    donation_type:    DonationType
    units_needed:     int
    urgency:          RequestUrgency
    status:           RequestStatus
    hospital_name:    str
    hospital_city:    str
    needed_by:        Optional[datetime]
    created_at:       datetime
    fulfilled_at:     Optional[datetime]
    escalation_count: int
    notes:            Optional[str]
    matches:          List[MatchResponse] = []

    class Config:
        from_attributes = True