import pytest
from services.matching_engine import score_donor, check_donor_eligibility
from services.compatibility import abo_score, antigen_score, is_abo_compatible, COMPATIBILITY_MAP
from unittest.mock import MagicMock
from datetime import date, timedelta
from core.roles import DonorStatus, DonationType


def test_blood_compatibility_map():
    assert "O-" in COMPATIBILITY_MAP["AB+"]
    assert len(COMPATIBILITY_MAP["AB+"]) == 8
    assert is_abo_compatible("O-", "AB+")
    assert not is_abo_compatible("A+", "O-")


def test_abo_scoring():
    assert abo_score("O+",  "O+")  == 40.0   # exact
    assert abo_score("O-",  "AB+") == 30.0   # universal donor
    assert abo_score("A+",  "O-")  == 0.0    # incompatible


def test_antigen_scoring():
    assert antigen_score({"Kell": True}, {"Kell": True})   == 10.0
    assert antigen_score({"Kell": False}, {"Kell": True})  == -20.0
    assert antigen_score(None, {"Kell": True})             == 0.0


def test_eligibility_whole_blood():
    donor = MagicMock()
    donor.gender = "M"
    donor.last_whole_blood_date  = date.today() - timedelta(days=91)
    donor.last_platelets_date    = None
    donor.last_plasma_date       = None
    result = check_donor_eligibility(donor)
    assert result["whole_blood"]["eligible"] is True
    assert result["platelets"]["eligible"]   is True


def test_eligibility_too_soon():
    donor = MagicMock()
    donor.gender = "M"
    donor.last_whole_blood_date = date.today() - timedelta(days=30)
    donor.last_platelets_date   = None
    donor.last_plasma_date      = None
    result = check_donor_eligibility(donor)
    assert result["whole_blood"]["eligible"] is False
    assert result["whole_blood"]["days_remaining"] == 60