import pytest
from core.security import hash_password, verify_password, create_token_pair, decode_token
from core.roles import UserRole
from schemas.auth import RegisterRequest


def test_password_hashing():
    h = hash_password("Test1234")
    assert verify_password("Test1234", h)
    assert not verify_password("wrong", h)


def test_jwt_lifecycle():
    tokens = create_token_pair("user-123", UserRole.DONOR, "test@test.com")
    payload = decode_token(tokens["access_token"])
    assert payload["sub"] == "user-123"
    assert payload["role"] == "donor"
    assert decode_token("bad.token.here") is None


def test_password_validation():
    with pytest.raises(Exception, match="8 characters"):
        RegisterRequest(email="a@a.com", password="short", role="donor")
    with pytest.raises(Exception, match="uppercase"):
        RegisterRequest(email="a@a.com", password="alllower1", role="donor")
    r = RegisterRequest(email="a@a.com", password="Valid123", role="donor")
    assert r.role == UserRole.DONOR