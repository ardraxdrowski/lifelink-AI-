import uuid
from datetime import datetime, date, timedelta
from sqlalchemy import Column, String, DateTime, Date, Integer, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from models.compat import JsonColumn
from sqlalchemy.orm import relationship
from database import Base


class Patient(Base):
    __tablename__ = "patients"
    id      = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), unique=True, nullable=False)

    full_name     = Column(String(255), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    guardian_name = Column(String(255), nullable=True)
    city          = Column(String(100), nullable=False)
    state         = Column(String(100), nullable=False)

    blood_group            = Column(String(5), nullable=False)
    antigen_requirements   = Column(JsonColumn, nullable=True)
    transfusion_cycle_days = Column(Integer, default=21)
    last_transfusion_date  = Column(Date, nullable=True)
    special_notes          = Column(Text, nullable=True)

    hospital_name  = Column(String(255), nullable=True)
    coordinator_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user        = relationship("User",         foreign_keys=[user_id], back_populates="patient")
    coordinator = relationship("User",         foreign_keys=[coordinator_id])
    requests    = relationship("BloodRequest", back_populates="patient")

    @property
    def next_transfusion_date(self):
        if self.last_transfusion_date and self.transfusion_cycle_days:
            return self.last_transfusion_date + timedelta(days=self.transfusion_cycle_days)
        return None

    @property
    def days_until_transfusion(self):
        nxt = self.next_transfusion_date
        return (nxt - date.today()).days if nxt else None