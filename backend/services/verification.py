import hashlib
import json
from datetime import date, timedelta, datetime
from typing import Tuple, Optional
from sqlalchemy.orm import Session

from models.donor import Donor
from schemas.donor import QuestionnairePayload
from core.roles import DonorStatus, DeferralReason, VerificationLevel


def _hash_questionnaire(payload: QuestionnairePayload) -> str:
    return hashlib.sha256(
        json.dumps(payload.model_dump(), sort_keys=True).encode()
    ).hexdigest()


def process_questionnaire(
    payload: QuestionnairePayload, donor: Donor, db: Session, ip_address: Optional[str] = None,
) -> Tuple[DonorStatus, Optional[DeferralReason], Optional[date]]:
    today = date.today()

    if payload.hiv_hepatitis:    return _perm(donor, db, DeferralReason.HIV_HEPATITIS,   payload, ip_address)
    if payload.chronic_disease:  return _perm(donor, db, DeferralReason.CHRONIC_DISEASE, payload, ip_address)
    if payload.iv_drug_use:      return _perm(donor, db, DeferralReason.IV_DRUG_USE,     payload, ip_address)
    if payload.high_risk_behavior: return _perm(donor, db, DeferralReason.HIGH_RISK,     payload, ip_address)

    if payload.tattoo_piercing_12m: return _temp(donor, db, DeferralReason.TATTOO_PIERCING, today + timedelta(365), payload, ip_address)
    if payload.surgery_12m:         return _temp(donor, db, DeferralReason.SURGERY,         today + timedelta(365), payload, ip_address)
    if payload.illness_3_12m:       return _temp(donor, db, DeferralReason.ILLNESS,         today + timedelta(90),  payload, ip_address)
    if payload.pregnant_or_birth_12m and donor.gender == "F":
        return _temp(donor, db, DeferralReason.PREGNANCY, today + timedelta(365), payload, ip_address)
    if payload.alcohol_24h: return _temp(donor, db, DeferralReason.ALCOHOL, today + timedelta(1), payload, ip_address)

    donor.status = DonorStatus.ACTIVE
    donor.deferral_reason = None; donor.deferral_until = None
    donor.questionnaire_completed = True
    donor.questionnaire_hash = _hash_questionnaire(payload)
    donor.declaration_signed_at = datetime.utcnow(); donor.declaration_ip = ip_address
    db.commit()
    return DonorStatus.ACTIVE, None, None


def _perm(donor, db, reason, payload, ip):
    donor.status = DonorStatus.PERMANENTLY_INELIGIBLE; donor.deferral_reason = reason
    donor.questionnaire_completed = True; donor.questionnaire_hash = _hash_questionnaire(payload)
    donor.declaration_signed_at = datetime.utcnow(); donor.declaration_ip = ip
    db.commit()
    return DonorStatus.PERMANENTLY_INELIGIBLE, reason, None


def _temp(donor, db, reason, until, payload, ip):
    donor.status = DonorStatus.TEMPORARILY_DEFERRED; donor.deferral_reason = reason; donor.deferral_until = until
    donor.questionnaire_completed = True; donor.questionnaire_hash = _hash_questionnaire(payload)
    donor.declaration_signed_at = datetime.utcnow(); donor.declaration_ip = ip
    db.commit()
    return DonorStatus.TEMPORARILY_DEFERRED, reason, until


def upgrade_verification_level(donor: Donor, db: Session, method: str):
    if method in ("abha", "lab_report"):
        if donor.verification_level < VerificationLevel.DIGITALLY_VERIFIED:
            donor.verification_level = VerificationLevel.DIGITALLY_VERIFIED
    elif method == "donation_slip":
        donor.verification_level = VerificationLevel.DONATION_VERIFIED
    db.commit()


def auto_lift_temporary_deferrals(db: Session) -> int:
    today   = date.today()
    expired = db.query(Donor).filter(
        Donor.status == DonorStatus.TEMPORARILY_DEFERRED, Donor.deferral_until <= today
    ).all()
    for donor in expired:
        donor.status = DonorStatus.ACTIVE; donor.deferral_reason = None; donor.deferral_until = None
    db.commit()
    return len(expired)