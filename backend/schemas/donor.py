from pydantic import BaseModel, field_validator, model_validator
from typing import Optional, List, Dict, Any
from datetime import date, datetime
from uuid import UUID
from core.roles import DonorStatus, VerificationLevel


class QuestionnairePayload(BaseModel):
    hiv_hepatitis:        bool
    chronic_disease:      bool
    iv_drug_use:          bool
    high_risk_behavior:   bool
    tattoo_piercing_12m:  bool
    surgery_12m:          bool
    illness_3_12m:        bool
    pregnant_or_birth_12m: Optional[bool] = None
    alcohol_24h:          bool
    declaration_accepted: bool

    @model_validator(mode="after")
    def declaration_must_be_accepted(self):
        if not self.declaration_accepted:
            raise ValueError("You must accept the legal declaration to proceed.")
        return self


class DonorCreateRequest(BaseModel):
    full_name:      str
    gender:         str
    date_of_birth:  date
    city:           str
    state:          str
    blood_group:    str
    donation_types: List[str] = ["whole_blood"]
    latitude:       Optional[float] = None
    longitude:      Optional[float] = None
    available_days:  Optional[List[str]] = None
    available_times: Optional[str] = None

    @field_validator("blood_group")
    @classmethod
    def valid_blood_group(cls, v):
        valid = {"A+","A-","B+","B-","AB+","AB-","O+","O-"}
        if v.upper() not in valid:
            raise ValueError(f"Invalid blood group")
        return v.upper()

    @field_validator("gender")
    @classmethod
    def valid_gender(cls, v):
        if v.upper() not in {"M","F","OTHER"}:
            raise ValueError("Gender must be M, F, or OTHER")
        return v.upper()

    @field_validator("date_of_birth")
    @classmethod
    def valid_age(cls, v):
        from datetime import date
        today = date.today()
        age = today.year - v.year - ((today.month, today.day) < (v.month, v.day))
        if age < 18: raise ValueError("Donor must be at least 18 years old")
        if age > 65: raise ValueError("Donor must be under 65 years old")
        return v


class DonorUpdateRequest(BaseModel):
    city:            Optional[str] = None
    state:           Optional[str] = None
    latitude:        Optional[float] = None
    longitude:       Optional[float] = None
    is_available:    Optional[bool] = None
    available_days:  Optional[List[str]] = None
    available_times: Optional[str] = None
    donation_types:  Optional[List[str]] = None


class DonorResponse(BaseModel):
    id:                   UUID
    full_name:            str
    blood_group:          str
    city:                 str
    state:                str
    donation_count:       int
    verification_level:   VerificationLevel
    status:               DonorStatus
    is_available:         bool
    streak:               int
    badges:               List[Any]
    lifepoints:           int
    last_whole_blood_date: Optional[date]
    response_rate:        float
    created_at:           datetime

    class Config:
        from_attributes = True


class DonorPublicResponse(BaseModel):
    id:                 UUID
    full_name:          str
    blood_group:        str
    city:               str
    is_available:       bool
    verification_level: VerificationLevel
    donation_count:     int
    response_rate:      float
    distance_km:        Optional[float] = None
    match_score:        Optional[float] = None

    class Config:
        from_attributes = True