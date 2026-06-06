import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base
from core.roles import UserRole


class User(Base):
    __tablename__ = "users"
    id            = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email         = Column(String(255), unique=True, nullable=False, index=True)
    phone         = Column(String(20),  unique=True, nullable=True,  index=True)
    password_hash = Column(String(255), nullable=False)
    role          = Column(SAEnum(UserRole), nullable=False)
    is_active     = Column(Boolean, default=True)
    created_at    = Column(DateTime, default=datetime.utcnow)
    updated_at    = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login    = Column(DateTime, nullable=True)

    donor      = relationship("Donor",     back_populates="user", uselist=False)
    patient    = relationship(
        "Patient",
        foreign_keys="Patient.user_id",
        back_populates="user",
        uselist=False,
    )
    audit_logs = relationship("AuditLog",  back_populates="user")