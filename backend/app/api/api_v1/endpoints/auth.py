from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api import deps
from app.core import security
from app.core.config import settings
from app.core.logger import log_auth_event
from app.db.models import AdminUser, User
from app.schemas.token import AdminUserResponse, Token
from app.schemas.tracking import CitizenLogin, CitizenRegister, CitizenResponse

router = APIRouter()


# Admin OAuth2 Password Flow (Preserved for backwards compatibility)
@router.post("/login", response_model=Token)
def login_access_token(
    request: Request,
    db: Session = Depends(deps.get_db),
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    """OAuth2 compatible token login for admin users."""
    ip_addr = request.client.host if request.client else "Unknown"
    user = db.query(AdminUser).filter(AdminUser.email == form_data.username).first()

    if not user or not security.verify_password(form_data.password, user.hashed_password):
        log_auth_event(form_data.username, success=False, ip_address=ip_addr)
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    if not user.is_active:
        log_auth_event(form_data.username, success=False, ip_address=ip_addr)
        raise HTTPException(status_code=400, detail="Inactive user")

    log_auth_event(form_data.username, success=True, ip_address=ip_addr)
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "access_token": security.create_access_token(
            user.id, expires_delta=access_token_expires
        ),
        "token_type": "bearer",
    }


@router.get("/me", response_model=AdminUserResponse)
def get_current_user_info(current_user: AdminUser = Depends(deps.get_current_admin)):
    """Get current admin user information."""
    return current_user


# Citizen User Registration & Authentication (Section 2.1 & Module 9)
@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
def register_citizen(
    data: CitizenRegister,
    db: Session = Depends(deps.get_db),
):
    """Register a new citizen user for scheme and loan application tracking."""
    existing_user = db.query(User).filter(User.email == data.email.lower()).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists. Please log in.",
        )

    hashed_pw = security.get_password_hash(data.password)
    new_user = User(
        email=data.email.lower(),
        hashed_password=hashed_pw,
        full_name=data.full_name,
        phone=data.phone,
        state=data.state,
        district=data.district,
        is_active=True,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = security.create_access_token(
        new_user.id,
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    return {
        "status": "success",
        "message": "Citizen account successfully created.",
        "user": CitizenResponse.model_validate(new_user),
        "access_token": token,
        "token_type": "bearer",
    }


@router.post("/citizen/login", response_model=dict)
def login_citizen(
    data: CitizenLogin,
    request: Request,
    db: Session = Depends(deps.get_db),
):
    """Authenticate citizen user and return Bearer JWT token."""
    ip_addr = request.client.host if request.client else "Unknown"
    user = db.query(User).filter(User.email == data.email.lower()).first()

    if not user or not security.verify_password(data.password, user.hashed_password):
        log_auth_event(data.email, success=False, ip_address=ip_addr)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if not user.is_active:
        log_auth_event(data.email, success=False, ip_address=ip_addr)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Citizen account is deactivated. Please contact support.",
        )

    log_auth_event(data.email, success=True, ip_address=ip_addr)
    token = security.create_access_token(
        user.id,
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    return {
        "status": "success",
        "access_token": token,
        "token_type": "bearer",
        "user": CitizenResponse.model_validate(user),
    }


@router.get("/profile", response_model=CitizenResponse)
def get_citizen_profile(current_user: User = Depends(deps.get_current_user)):
    """Retrieve verified citizen profile."""
    return current_user
