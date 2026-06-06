from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
from database import get_db
from models.user import User
from models.blood_request import BloodRequest
from models.match import Match
from middleware.auth import get_current_user
from middleware.audit_log import log_action, AuditAction
from core.exceptions import NotFoundException
from core.roles import MatchStatus, RequestStatus

router = APIRouter(prefix="/requests", tags=["matches"])


@router.post("/{request_id}/matches/{match_id}/confirm")
def confirm_match(request_id: UUID, match_id: UUID,
                  db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    match = db.query(Match).filter(Match.id == match_id, Match.request_id == request_id).first()
    if not match: raise NotFoundException("Match")
    match.status = MatchStatus.CONFIRMED; match.confirmed_at = datetime.utcnow()
    req = db.query(BloodRequest).filter(BloodRequest.id == request_id).first()
    if req: req.status = RequestStatus.CONFIRMED
    db.commit()
    log_action(db, AuditAction.MATCH_CONFIRMED, user_id= current_user.id, entity="Match", entity_id=match_id)
    return {"message": "Match confirmed. Appointment details will be sent shortly."}


@router.post("/{request_id}/matches/{match_id}/decline")
def decline_match(request_id: UUID, match_id: UUID, reason: Optional[str] = None,
                  db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    match = db.query(Match).filter(Match.id == match_id, Match.request_id == request_id).first()
    if not match: raise NotFoundException("Match")
    match.status = MatchStatus.DECLINED; match.responded_at = datetime.utcnow(); match.decline_reason = reason
    db.commit()
    log_action(db, AuditAction.MATCH_DECLINED, user_id=current_user.id, entity="Match",
               entity_id=match_id, extra_data={"reason": reason})
    return {"message": "Match declined. Other donors will be contacted."}