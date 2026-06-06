from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from models.donation_history import AuditLog
from uuid import UUID


def log_action(
    db: Session,
    action: str,
    user_id: Optional[UUID] = None,
    entity: Optional[str] = None,
    entity_id: Optional[str] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
    extra_data: Optional[Dict[str, Any]] = None,
    status: str = "success",
):
    entry = AuditLog(
        user_id=user_id, action=action, entity=entity,
        entity_id=str(entity_id) if entity_id else None,
        ip_address=ip_address, user_agent=user_agent,
        extra_data=extra_data, status=status, timestamp=datetime.utcnow(),
    )
    db.add(entry)
    db.commit()


class AuditAction:
    LOGIN = "LOGIN"; LOGOUT = "LOGOUT"; LOGIN_FAILED = "LOGIN_FAILED"
    TOKEN_REFRESHED = "TOKEN_REFRESHED"
    DONOR_REGISTERED = "DONOR_REGISTERED"; DONOR_VERIFIED = "DONOR_VERIFIED"
    DONOR_DEFERRED = "DONOR_DEFERRED"; DONOR_AVAILABILITY_SET = "DONOR_AVAILABILITY_SET"
    DONOR_QUESTIONNAIRE = "DONOR_QUESTIONNAIRE_SUBMITTED"
    REQUEST_CREATED = "REQUEST_CREATED"; REQUEST_CANCELLED = "REQUEST_CANCELLED"
    REQUEST_FULFILLED = "REQUEST_FULFILLED"; REQUEST_ESCALATED = "REQUEST_ESCALATED"
    MATCH_RUN = "MATCH_RUN"; MATCH_NOTIFIED = "MATCH_NOTIFIED"
    MATCH_CONFIRMED = "MATCH_CONFIRMED"; MATCH_DECLINED = "MATCH_DECLINED"
    USER_DEACTIVATED = "USER_DEACTIVATED"; ROLE_CHANGED = "ROLE_CHANGED"
    BROADCAST_SENT = "BROADCAST_SENT"; AUDIT_LOG_VIEWED = "AUDIT_LOG_VIEWED"