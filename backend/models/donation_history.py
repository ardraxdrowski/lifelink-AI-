import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from models.compat import JsonColumn
from sqlalchemy.orm import relationship
from database import Base


class DonationHistory(Base):
    __tablename__ = "donation_history"
    id         = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    donor_id   = Column(UUID(as_uuid=True), ForeignKey("donors.id"),         nullable=False)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id"),       nullable=True)
    request_id = Column(UUID(as_uuid=True), ForeignKey("blood_requests.id"), nullable=True)

    donation_type = Column(String(20), nullable=False)
    units_donated = Column(Integer, default=1)
    hospital_name = Column(String(255), nullable=True)
    donated_at    = Column(DateTime, nullable=False)
    verified      = Column(String(10), default="pending")
    slip_url      = Column(String(500), nullable=True)
    created_at    = Column(DateTime, default=datetime.utcnow)

    donor   = relationship("Donor",        back_populates="donation_history")
    patient = relationship("Patient")
    request = relationship("BloodRequest")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id         = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id    = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    action     = Column(String(100), nullable=False)
    entity     = Column(String(100), nullable=True)
    entity_id  = Column(String(100), nullable=True)
    ip_address = Column(String(45),  nullable=True)
    user_agent = Column(String(255), nullable=True)
    extra_data = Column(JsonColumn, nullable=True)
    status     = Column(String(20), default="success")
    timestamp  = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User", back_populates="audit_logs")