import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Float, ForeignKey, Enum as SAEnum, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base
from core.roles import RequestStatus, RequestUrgency, DonationType


class BloodRequest(Base):
    __tablename__ = "blood_requests"
    id         = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"), nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"),    nullable=False)

    blood_group   = Column(String(5), nullable=False)
    donation_type = Column(SAEnum(DonationType), default=DonationType.WHOLE_BLOOD)
    units_needed  = Column(Integer, default=1)
    urgency       = Column(SAEnum(RequestUrgency), default=RequestUrgency.MEDIUM)
    status        = Column(SAEnum(RequestStatus),  default=RequestStatus.OPEN)

    hospital_name = Column(String(255), nullable=False)
    hospital_city = Column(String(100), nullable=False)
    hospital_lat  = Column(Float, nullable=True)
    hospital_lng  = Column(Float, nullable=True)

    needed_by        = Column(DateTime, nullable=True)
    created_at       = Column(DateTime, default=datetime.utcnow)
    matched_at       = Column(DateTime, nullable=True)
    fulfilled_at     = Column(DateTime, nullable=True)
    escalated_at     = Column(DateTime, nullable=True)
    escalation_count = Column(Integer, default=0)
    notes            = Column(Text, nullable=True)

    patient = relationship("Patient",    back_populates="requests")
    creator = relationship("User",       foreign_keys=[created_by])
    matches = relationship("Match",      back_populates="request")