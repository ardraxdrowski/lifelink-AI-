from datetime import date
from typing import List, Tuple, Optional, Dict, Any
from sqlalchemy.orm import Session
from haversine import haversine, Unit

from models.donor import Donor
from models.blood_request import BloodRequest
from models.match import Match
from core.roles import DonorStatus, MatchStatus, DonationType, DONATION_GAPS
from services.compatibility import abo_score, antigen_score


def _proximity_score(
    donor_lat, donor_lng, hospital_lat, hospital_lng
) -> Tuple[float, Optional[float]]:
    if not all([donor_lat, donor_lng, hospital_lat, hospital_lng]):
        return 12.5, None
    dist = haversine((donor_lat, donor_lng), (hospital_lat, hospital_lng), unit=Unit.KILOMETERS)
    return round(max(0.0, 25.0 - dist / 5.0), 2), round(dist, 2)


def _availability_score(donor: Donor, donation_type: DonationType) -> float:
    if not donor.is_available or donor.status == DonorStatus.TEMPORARILY_DEFERRED:
        return 0.0
    today = date.today()
    if donation_type == DonationType.WHOLE_BLOOD:
        last_date    = donor.last_whole_blood_date
        gap_required = DONATION_GAPS[DonationType.WHOLE_BLOOD][donor.gender if donor.gender in {"M","F"} else "OTHER"]
    elif donation_type == DonationType.PLATELETS:
        last_date    = donor.last_platelets_date
        gap_required = 7
    else:
        last_date    = donor.last_plasma_date
        gap_required = 28

    if not last_date: return 20.0
    days_since = (today - last_date).days
    if days_since >= gap_required:           return 20.0
    elif days_since >= gap_required * 0.9:   return 10.0
    return 0.0


def score_donor(
    donor: Donor,
    request: BloodRequest,
    patient_antigen_requirements: Optional[Dict] = None,
) -> Tuple[float, Dict[str, float], Optional[float]]:
    blood = abo_score(donor.blood_group, request.blood_group)
    if blood == 0:
        return 0.0, {}, None

    antigen = antigen_score(donor.antigen_profile, patient_antigen_requirements)
    if antigen < 0:
        return 0.0, {}, None

    prox, dist_km = _proximity_score(
        donor.latitude, donor.longitude, request.hospital_lat, request.hospital_lng
    )
    avail = _availability_score(donor, request.donation_type)
    rr    = round(donor.response_rate * 15, 2)
    total = blood + antigen + prox + avail + rr

    return round(total, 2), {
        "blood_type": blood, "antigen": antigen,
        "proximity": prox, "availability": avail, "response_rate": rr,
    }, dist_km


def run_matching(
    db: Session,
    request: BloodRequest,
    patient_antigen_requirements: Optional[Dict] = None,
    top_n: int = 10,
) -> List[Match]:
    candidates = db.query(Donor).filter(
        Donor.status == DonorStatus.ACTIVE,
        Donor.is_available == True,
        Donor.questionnaire_completed == True,
    ).all()
    #print("Candidates found:", len(candidates))
    scored = []
    for donor in candidates:
        #print("Checking donor:", donor.id, donor.blood_group)
        if request.donation_type not in (donor.donation_types or ["whole_blood"]):
            #print("Rejected donation type")
            continue
        total, breakdown, dist_km = score_donor(donor, request, patient_antigen_requirements)
        #print("Score:", total)
        if total > 0:
            scored.append((total, breakdown, dist_km, donor))

    scored.sort(key=lambda x: x[0], reverse=True)
    #print("Scored donors:", len(scored))

    matches = []
    for total, breakdown, dist_km, donor in scored[:top_n]:
        m = Match(
            request_id=request.id, 
            donor_id=donor.id, 
            score=total,
            blood_type_score=breakdown.get("blood_type", 0),
            proximity_score=breakdown.get("proximity", 0),
            availability_score=breakdown.get("availability", 0),
            response_rate_score=breakdown.get("response_rate", 0),
            distance_km=dist_km, 
            status=MatchStatus.PENDING,
        )
        db.add(m)
        matches.append(m)

    db.commit()
    return matches


def check_donor_eligibility(donor: Donor) -> Dict[str, Any]:
    from datetime import timedelta
    today  = date.today()
    result = {}
    for dtype, last_date, gap in [
        (DonationType.WHOLE_BLOOD, donor.last_whole_blood_date,
         DONATION_GAPS[DonationType.WHOLE_BLOOD][donor.gender if donor.gender in {"M","F"} else "OTHER"]),
        (DonationType.PLATELETS, donor.last_platelets_date, 7),
        (DonationType.PLASMA,    donor.last_plasma_date,    28),
    ]:
        if not last_date:
            result[dtype.value] = {"eligible": True, "days_remaining": 0, "message": "Eligible now ✓"}
        else:
            days_remaining = max(0, gap - (today - last_date).days)
            eligible_date  = last_date + timedelta(days=gap)
            result[dtype.value] = {
                "eligible":      days_remaining == 0,
                "eligible_date": eligible_date.isoformat(),
                "days_remaining": days_remaining,
                "message": "Eligible now ✓" if days_remaining == 0
                           else f"Eligible in {days_remaining} days ({eligible_date.strftime('%b %d, %Y')})",
            }
    return result