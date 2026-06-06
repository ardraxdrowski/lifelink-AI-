from pydantic import BaseModel, field_validator
from typing import Optional, Dict, Any
from datetime import date, datetime
from uuid import UUID


class PatientCreateRequest(BaseModel):
    full_name:             str
    date_of_birth:         date
    guardian_name:         Optional[str] = None
    city:                  str
    state:                 str
    blood_group:           str
    transfusion_cycle_days: int = 21
    last_transfusion_date:  Optional[date] = None
    hospital_name:          Optional[str] = None
    antigen_requirements:   Optional[Dict[str, Any]] = None
    special_notes:          Optional[str] = None

    @field_validator("blood_group")
    @classmethod
    def valid_blood_group(cls, v):
        valid = {"A+","A-","B+","B-","AB+","AB-","O+","O-"}
        if v.upper() not in valid: raise ValueError("Invalid blood group")
        return v.upper()


class PatientUpdateRequest(BaseModel):
    guardian_name:          Optional[str] = None
    hospital_name:          Optional[str] = None
    transfusion_cycle_days: Optional[int] = None
    last_transfusion_date:  Optional[date] = None
    special_notes:          Optional[str] = None
    antigen_requirements:   Optional[Dict[str, Any]] = None


class PatientResponse(BaseModel):
    id:                    UUID
    full_name:             str
    blood_group:           str
    city:                  str
    state:                 str
    transfusion_cycle_days: int
    last_transfusion_date:  Optional[date]
    next_transfusion_date:  Optional[date]
    days_until_transfusion: Optional[int]
    hospital_name:          Optional[str]
    created_at:             datetime

    class Config:
        from_attributes = True