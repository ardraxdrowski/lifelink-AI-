"""
Gamification service — badges, streaks, lifepoints.
Called after every confirmed donation.
"""
from datetime import date
from typing import List, Dict
from sqlalchemy.orm import Session
from models.donor import Donor

BADGE_DEFINITIONS = [
    {"id": "first_drop",    "label": "First Drop",    "icon": "💧", "condition": lambda d: d.donation_count >= 1},
    {"id": "third_time",    "label": "Thrice Hero",   "icon": "🩸", "condition": lambda d: d.donation_count >= 3},
    {"id": "10x_donor",     "label": "10x Donor",     "icon": "⭐", "condition": lambda d: d.donation_count >= 10},
    {"id": "25x_legend",    "label": "Legend",        "icon": "🏆", "condition": lambda d: d.donation_count >= 25},
    {"id": "streak_3",      "label": "On a Roll",     "icon": "🔥", "condition": lambda d: d.streak >= 3},
    {"id": "verified",      "label": "Verified Hero", "icon": "✅", "condition": lambda d: d.verification_level >= 2},
    {"id": "rapid_response","label": "Quick Responder","icon":"⚡", "condition": lambda d: d.response_rate >= 0.9},
]

POINTS_TABLE = {
    "whole_blood_donation": 50,
    "platelets_donation":   30,
    "plasma_donation":      20,
    "referral_registered":  20,
    "referral_donated":     30,
    "profile_verified":     15,
    "streak_bonus":         25,
    "milestone_bonus":      50,
}


def award_points(donor: Donor, action: str, db: Session) -> int:
    pts = POINTS_TABLE.get(action, 0)
    if pts:
        donor.lifepoints += pts
        db.commit()
    return pts


def update_badges(donor: Donor, db: Session) -> List[Dict]:
    existing_ids = {b["id"] for b in (donor.badges or [])}
    new_badges   = list(donor.badges or [])
    awarded      = []

    for badge in BADGE_DEFINITIONS:
        if badge["id"] not in existing_ids and badge["condition"](donor):
            new_badge = {"id": badge["id"], "label": badge["label"], "icon": badge["icon"]}
            new_badges.append(new_badge)
            awarded.append(new_badge)

    if awarded:
        donor.badges = new_badges
        db.commit()

    return awarded


def update_streak(donor: Donor, db: Session) -> int:
    """Call after each donation. Returns new streak count."""
    if donor.last_whole_blood_date:
        days_since = (date.today() - donor.last_whole_blood_date).days
        # streak maintained if donated within cycle window
        if days_since <= 100:
            donor.streak += 1
        else:
            donor.streak = 1
    else:
        donor.streak = 1

    db.commit()
    return donor.streak


def post_donation_rewards(donor: Donor, donation_type: str, db: Session) -> Dict:
    """One-call rewards processing after a confirmed donation."""
    action_map = {
        "whole_blood": "whole_blood_donation",
        "platelets":   "platelets_donation",
        "plasma":      "plasma_donation",
    }
    pts     = award_points(donor, action_map.get(donation_type, "whole_blood_donation"), db)
    streak  = update_streak(donor, db)
    badges  = update_badges(donor, db)

    if streak % 3 == 0:
        pts += award_points(donor, "streak_bonus", db)

    milestones = [1, 5, 10, 25, 50]
    if donor.donation_count in milestones:
        pts += award_points(donor, "milestone_bonus", db)

    return {"points_earned": pts, "new_streak": streak, "new_badges": badges}