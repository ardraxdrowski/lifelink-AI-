"""
Blood compatibility service.
Handles ABO/Rh matching and extended antigen compatibility for Thalassemia patients.
"""
from typing import Dict, Optional, List


COMPATIBILITY_MAP: Dict[str, List[str]] = {
    "A+":  ["A+", "A-", "O+", "O-"],
    "A-":  ["A-", "O-"],
    "B+":  ["B+", "B-", "O+", "O-"],
    "B-":  ["B-", "O-"],
    "AB+": ["AB+", "AB-", "A+", "A-", "B+", "B-", "O+", "O-"],
    "AB-": ["AB-", "A-", "B-", "O-"],
    "O+":  ["O+", "O-"],
    "O-":  ["O-"],
}

UNIVERSAL_DONORS = {"O-"}


def is_abo_compatible(donor_group: str, recipient_group: str) -> bool:
    return donor_group in COMPATIBILITY_MAP.get(recipient_group, [])


def abo_score(donor_group: str, requested_group: str) -> float:
    """Returns 0–40 score."""
    compatible = COMPATIBILITY_MAP.get(requested_group, [])
    if donor_group not in compatible:    return 0.0
    if donor_group == requested_group:   return 40.0
    if donor_group in UNIVERSAL_DONORS:  return 30.0
    return 25.0


def antigen_score(
    donor_antigens: Optional[Dict],
    patient_requirements: Optional[Dict],
) -> float:
    """
    +10 if compatible, -20 if mismatch (safety penalty), 0 if no data.
    """
    if not donor_antigens or not patient_requirements:
        return 0.0
    for antigen, required_positive in patient_requirements.items():
        donor_has = donor_antigens.get(antigen)
        if donor_has is None:
            return 0.0
        if required_positive != donor_has:
            return -20.0
    return 10.0


def get_compatibility_summary(
    donor_group: str,
    donor_antigens: Optional[Dict],
    patient_group: str,
    patient_requirements: Optional[Dict],
) -> Dict:
    abo = abo_score(donor_group, patient_group)
    ant = antigen_score(donor_antigens, patient_requirements)
    return {
        "abo_compatible":     abo > 0,
        "abo_score":          abo,
        "antigen_score":      ant,
        "antigen_safe":       ant >= 0,
        "total_blood_score":  abo + ant,
        "recommended":        abo > 0 and ant >= 0,
    }