import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Date, Float, Integer, ForeignKey, Enum as SAEnum, Text
from sqlalchemy.dialects.postgresql import UUID
from models.compat import JsonColumn, StringArrayColumn
from sqlalchemy.orm import relationship
from database import Base
from core.roles import DonorStatus, VerificationLevel, DeferralReason


class Donor(Base):
    __tablename__ = "donors"
    id      = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), unique=True, nullable=False)

    full_name     = Column(String(255), nullable=False)
    gender        = Column(String(10),  nullable=False)
    date_of_birth = Column(Date, nullable=False)
    city          = Column(String(100), nullable=False)
    state         = Column(String(100), nullable=False)
    latitude      = Column(Float, nullable=True)
    longitude     = Column(Float, nullable=True)

    blood_group     = Column(String(5),  nullable=False)
    antigen_profile = Column(JsonColumn, nullable=True)
    donation_types  = Column(StringArrayColumn, default=["whole_blood"])

    donation_count         = Column(Integer, default=0)
    last_whole_blood_date  = Column(Date, nullable=True)
    last_platelets_date    = Column(Date, nullable=True)
    last_plasma_date       = Column(Date, nullable=True)
    total_units_donated    = Column(Integer, default=0)
    response_rate          = Column(Float, default=1.0)
    avg_response_time_mins = Column(Float, nullable=True)

    is_available    = Column(Boolean, default=True)
    available_days  = Column(StringArrayColumn, nullable=True)
    available_times = Column(String(100), nullable=True)

    verification_level     = Column(SAEnum(VerificationLevel), default=VerificationLevel.SELF_DECLARED)
    abha_linked            = Column(Boolean, default=False)
    id_document_url        = Column(String(500), nullable=True)
    blood_proof_url        = Column(String(500), nullable=True)
    questionnaire_completed = Column(Boolean, default=False)
    questionnaire_hash     = Column(String(64), nullable=True)
    declaration_signed_at  = Column(DateTime, nullable=True)
    declaration_ip         = Column(String(45), nullable=True)

    status          = Column(SAEnum(DonorStatus), default=DonorStatus.PENDING_VERIFICATION)
    deferral_reason = Column(SAEnum(DeferralReason), nullable=True)
    deferral_until  = Column(Date, nullable=True)

    streak        = Column(Integer, default=0)
    badges        = Column(JsonColumn, default=list)
    lifepoints    = Column(Integer, default=0)
    referral_code = Column(String(20), unique=True, nullable=True)
    referred_by   = Column(UUID(as_uuid=True), ForeignKey("donors.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user             = relationship("User",            back_populates="donor")
    matches          = relationship("Match",           back_populates="donor")
    donation_history = relationship("DonationHistory", back_populates="donor")