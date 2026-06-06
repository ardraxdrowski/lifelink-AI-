import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, Float, ForeignKey, Enum as SAEnum, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base
from core.roles import MatchStatus


class Match(Base):
    __tablename__ = "matches"
    id         = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    request_id = Column(UUID(as_uuid=True), ForeignKey("blood_requests.id"), nullable=False)
    donor_id   = Column(UUID(as_uuid=True), ForeignKey("donors.id"),         nullable=False)

    score               = Column(Float, nullable=False)
    blood_type_score    = Column(Float, default=0)
    proximity_score     = Column(Float, default=0)
    availability_score  = Column(Float, default=0)
    response_rate_score = Column(Float, default=0)
    distance_km         = Column(Float, nullable=True)

    status         = Column(SAEnum(MatchStatus), default=MatchStatus.PENDING)
    notified_at    = Column(DateTime, nullable=True)
    responded_at   = Column(DateTime, nullable=True)
    confirmed_at   = Column(DateTime, nullable=True)
    donated_at     = Column(DateTime, nullable=True)
    decline_reason = Column(String(255), nullable=True)
    created_at     = Column(DateTime, default=datetime.utcnow)

    request = relationship("BloodRequest", back_populates="matches")
    donor   = relationship("Donor",        back_populates="matches")