from datetime import datetime
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from database import get_db
from schemas.auth import RegisterRequest, LoginRequest, TokenResponse, RefreshRequest, UserResponse
from models.user import User
from core.security import hash_password, verify_password, create_token_pair, decode_token
from core.exceptions import ConflictException, CredentialsException
from middleware.auth import get_current_user
from middleware.audit_log import log_action, AuditAction
from middleware.rate_limiter import sensitive_rate_limit
from uuid import UUID

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=201)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    sensitive_rate_limit(request)
    if db.query(User).filter(User.email == payload.email).first():
        raise ConflictException("Email already registered")
    if payload.phone and db.query(User).filter(User.phone == payload.phone).first():
        raise ConflictException("Phone number already registered")
    user = User(email=payload.email, phone=payload.phone,
                password_hash=hash_password(payload.password), role=payload.role)
    db.add(user); db.commit(); db.refresh(user)
    log_action(db, AuditAction.DONOR_REGISTERED, user_id=user.id, entity="User",
               entity_id=str(user.id), ip_address=request.client.host)
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    sensitive_rate_limit(request)
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        log_action(db, AuditAction.LOGIN_FAILED, ip_address=request.client.host,
                   extra_data={"email": payload.email}, status="failure")
        raise CredentialsException("Invalid email or password")
    if not user.is_active:
        raise CredentialsException("Account deactivated. Contact support.")
    user.last_login = datetime.utcnow(); db.commit()
    tokens = create_token_pair(str(user.id), user.role, user.email)
    log_action(db, AuditAction.LOGIN, user_id=user.id, ip_address=request.client.host,
               user_agent=request.headers.get("user-agent"))
    return TokenResponse(**tokens, role=user.role, user_id=str(user.id))


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(payload: RefreshRequest, db: Session = Depends(get_db)):
    data = decode_token(payload.refresh_token)
    if not data or data.get("type") != "refresh":
        raise CredentialsException("Invalid or expired refresh token")
    user = db.query(User).filter(User.id == UUID(data["sub"]),User.is_active == True).first()
    if not user: raise CredentialsException()
    tokens = create_token_pair(str(user.id), user.role, user.email)
    return TokenResponse(**tokens, role=user.role, user_id=str(user.id))


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user