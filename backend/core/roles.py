from enum import Enum


class UserRole(str, Enum):
    ADMIN       = "admin"
    COORDINATOR = "coordinator"
    DONOR       = "donor"
    PATIENT     = "patient"


class DonorStatus(str, Enum):
    ACTIVE                 = "active"
    TEMPORARILY_DEFERRED   = "temporarily_deferred"
    PERMANENTLY_INELIGIBLE = "permanently_ineligible"
    PENDING_VERIFICATION   = "pending_verification"


class VerificationLevel(int, Enum):
    SELF_DECLARED      = 1
    DIGITALLY_VERIFIED = 2
    DONATION_VERIFIED  = 3


class DonationType(str, Enum):
    WHOLE_BLOOD = "whole_blood"
    PLATELETS   = "platelets"
    PLASMA      = "plasma"


class RequestStatus(str, Enum):
    OPEN      = "open"
    MATCHING  = "matching"
    NOTIFIED  = "notified"
    CONFIRMED = "confirmed"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"
    EXPIRED   = "expired"


class RequestUrgency(str, Enum):
    LOW      = "low"
    MEDIUM   = "medium"
    HIGH     = "high"
    CRITICAL = "critical"


class MatchStatus(str, Enum):
    PENDING     = "pending"
    NOTIFIED    = "notified"
    CONFIRMED   = "confirmed"
    DECLINED    = "declined"
    DONATED     = "donated"
    NO_RESPONSE = "no_response"


class DeferralReason(str, Enum):
    TATTOO_PIERCING = "tattoo_piercing"
    SURGERY         = "surgery"
    ILLNESS         = "illness"
    PREGNANCY       = "pregnancy"
    ALCOHOL         = "alcohol"
    HIV_HEPATITIS   = "hiv_hepatitis"
    CHRONIC_DISEASE = "chronic_disease"
    IV_DRUG_USE     = "iv_drug_use"
    HIGH_RISK       = "high_risk"


DONATION_GAPS = {
    DonationType.WHOLE_BLOOD: {"M": 90, "F": 120, "OTHER": 90},
    DonationType.PLATELETS:   {"M": 7,  "F": 7,   "OTHER": 7},
    DonationType.PLASMA:      {"M": 28, "F": 28,  "OTHER": 28},
}

DEFERRAL_DURATIONS = {
    DeferralReason.TATTOO_PIERCING: 365,
    DeferralReason.SURGERY:         365,
    DeferralReason.ILLNESS:         90,
    DeferralReason.PREGNANCY:       365,
    DeferralReason.ALCOHOL:         1,
}

ROLE_PERMISSIONS = {
    UserRole.ADMIN: {
        "view_all_users", "manage_users", "view_audit_logs",
        "manage_cities", "national_analytics", "city_analytics",
        "create_request", "run_matching", "broadcast_all",
        "broadcast_city", "view_donor_scores",
    },
    UserRole.COORDINATOR: {
        "city_analytics", "create_request", "run_matching",
        "broadcast_city", "view_donor_scores", "manage_patients",
    },
    UserRole.DONOR: {
        "view_own_profile", "update_availability",
        "view_own_donations", "view_own_requests",
    },
    UserRole.PATIENT: {
        "view_own_profile", "create_request",
        "view_own_requests", "view_own_transfusions",
    },
}


def has_permission(role: UserRole, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, set())