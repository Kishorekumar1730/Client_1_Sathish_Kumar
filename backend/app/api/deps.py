from collections.abc import Generator

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import SessionLocal
from app.db.models import AdminUser, User
from app.schemas.token import TokenPayload

reusable_oauth2 = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login"
)

reusable_oauth2_optional = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login",
    auto_error=False,
)


def get_db() -> Generator:
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()


def get_current_admin(
    db: Session = Depends(get_db), token: str = Depends(reusable_oauth2)
) -> AdminUser:
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        )
    user = db.query(AdminUser).filter(AdminUser.id == int(token_data.sub)).first()
    if not user:
        raise HTTPException(status_code=404, detail="Admin user not found")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return user


def get_current_admin_optional(
    db: Session = Depends(get_db), token: str | None = Depends(reusable_oauth2_optional)
) -> AdminUser | None:
    """Retrieve authenticated admin if token provided, otherwise return None without raising 401."""
    if not token:
        return None
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
        return db.query(AdminUser).filter(AdminUser.id == int(token_data.sub)).first()
    except Exception:
        return None


def get_current_user(
    db: Session = Depends(get_db), token: str = Depends(reusable_oauth2)
) -> User:
    """Retrieve authenticated citizen user from Bearer JWT."""
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
        if not token_data.sub:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )

    # First check User table
    user = db.query(User).filter(User.id == int(token_data.sub)).first()
    if not user:
        # Check if admin user is masquerading/testing
        admin = db.query(AdminUser).filter(AdminUser.id == int(token_data.sub)).first()
        if admin:
            # Create or link a shadow citizen profile for the admin
            user = db.query(User).filter(User.email == admin.email).first()
            if not user:
                user = User(
                    email=admin.email,
                    hashed_password=admin.hashed_password,
                    full_name=admin.full_name or "Administrator",
                    is_active=True,
                )
                db.add(user)
                db.commit()
                db.refresh(user)

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Citizen user not found")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive citizen account")
    return user
