import pytest
from core.roles import RequestStatus, RequestUrgency, DonationType
from schemas.request import BloodRequestCreate
from uuid import uuid4


def test_blood_request_schema():
    req = BloodRequestCreate(
        patient_id=uuid4(), blood_group="O+",
        hospital_name="KMC", hospital_city="Kozhikode",
        urgency=RequestUrgency.HIGH,
    )
    assert req.blood_group == "O+"
    assert req.donation_type == DonationType.WHOLE_BLOOD


def test_invalid_blood_group():
    with pytest.raises(Exception):
        BloodRequestCreate(patient_id=uuid4(), blood_group="Z+",
                           hospital_name="KMC", hospital_city="Kozhikode")


def test_units_validation():
    with pytest.raises(Exception):
        BloodRequestCreate(patient_id=uuid4(), blood_group="A+",
                           hospital_name="KMC", hospital_city="Kozhikode", units_needed=99)