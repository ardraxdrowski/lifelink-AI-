from fastapi import Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import get_db
from core.security import decode_token
from core.roles import UserRole
from core.exceptions import CredentialsException, PermissionDeniedException
from models.user import User
from uuid import UUID

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    token = credentials.credentials
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise CredentialsException("Invalid or expired access token")
    user = db.query(User).filter(User.id == UUID(payload.get("sub")),User.is_active == True).first()
    if not user:
        raise CredentialsException("User not found or deactivated")
    return user


def require_roles(*roles: UserRole):
    def _check(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise PermissionDeniedException(f"Required role: {[r.value for r in roles]}")
        return user
    return _check


def admin_only(user: User = Depends(require_roles(UserRole.ADMIN))) -> User:
    return user

def coordinator_or_admin(user: User = Depends(require_roles(UserRole.COORDINATOR, UserRole.ADMIN))) -> User:
    return user

def donor_only(user: User = Depends(require_roles(UserRole.DONOR))) -> User:
    return user

def patient_only(user: User = Depends(require_roles(UserRole.PATIENT))) -> User:
    return user

def any_authenticated(user: User = Depends(get_current_user)) -> User:
    return user