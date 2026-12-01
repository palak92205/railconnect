
import secrets
import hashlib

from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.database.models import User
from backend.database.auth_models import RevokedToken, PasswordResetToken

from backend.security import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token,
    decode_access_token
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

bearer_scheme = HTTPBearer(auto_error=False)


# -------------------------
# Request Schemas
# -------------------------

class SignupRequest(BaseModel):
    full_name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    reset_token: str
    new_password: str = Field(min_length=8)


# -------------------------
# Signup API
# -------------------------

@router.post("/signup")
def signup(
    user_data: SignupRequest,
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_user = User(
        full_name=user_data.full_name,
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        role="user",
        is_active=True
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully",
        "user_id": new_user.id,
        "full_name": new_user.full_name,
        "email": new_user.email,
        "role": new_user.role,
        "is_active": new_user.is_active
    }


# -------------------------
# Login API
# -------------------------

@router.post("/login")
def login(
    user_data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if not user or not verify_password(
        user_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account has been deactivated"
        )

    access_token = create_access_token(user.id)

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role,
        "is_active": user.is_active
    }


# -------------------------
# Forgot Password API
# -------------------------

@router.post("/forgot-password")
def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == request.email
    ).first()

    if not user:
        return {
            "message": "If the email is registered, password reset instructions will be provided."
        }

    reset_token = secrets.token_urlsafe(32)

    token_hash = hashlib.sha256(
        reset_token.encode("utf-8")
    ).hexdigest()

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)

    # Invalidate previous unused tokens
    previous_tokens = db.query(PasswordResetToken).filter(
        PasswordResetToken.user_id == user.id,
        PasswordResetToken.is_used == False
    ).all()

    for old_token in previous_tokens:
        old_token.is_used = True

    new_reset_token = PasswordResetToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=expires_at,
        is_used=False
    )

    db.add(new_reset_token)
    db.commit()

    return {
        "message": "Password reset token generated successfully",
        "reset_token": reset_token,
        "expires_in_minutes": 15
    }


# -------------------------
# Reset Password API
# -------------------------

@router.post("/reset-password")
def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    # Hash the supplied token
    supplied_token = request.reset_token.strip()

    token_hash = hashlib.sha256(
        supplied_token.encode("utf-8")
    ).hexdigest()

    # Find matching unused token
    reset_record = db.query(PasswordResetToken).filter(
        PasswordResetToken.token_hash == token_hash,
        PasswordResetToken.is_used == False
    ).first()

    if reset_record is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid or already used reset token"
        )

    # Check token expiry
    current_time = datetime.now(timezone.utc)
    expiry_time = reset_record.expires_at

    if expiry_time.tzinfo is None:
        expiry_time = expiry_time.replace(tzinfo=timezone.utc)

    if expiry_time <= current_time:
        raise HTTPException(
            status_code=400,
            detail="Password reset token has expired"
        )

    # Find user
    user = db.query(User).filter(
        User.id == reset_record.user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Update password and invalidate token
    user.hashed_password = hash_password(request.new_password)
    reset_record.is_used = True

    db.commit()

    return {
        "message": "Password reset successful. Please login with your new password."
    }


# -------------------------
# Current User Authentication
# -------------------------

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication token is required"
        )

    token = credentials.credentials

    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    token_id = payload.get("jti")

    if not token_id:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

    revoked_token = db.query(RevokedToken).filter(
        RevokedToken.jti == token_id
    ).first()

    if revoked_token:
        raise HTTPException(
            status_code=401,
            detail="You have logged out. Please login again."
        )

    user_id = verify_access_token(token)

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account has been deactivated"
        )

    return user


# -------------------------
# Current User Profile API
# -------------------------

@router.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "user_id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "role": current_user.role,
        "is_active": current_user.is_active
    }


# -------------------------
# Admin Authentication
# -------------------------

def get_current_admin(
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return current_user


# -------------------------
# Logout API
# -------------------------

@router.post("/logout")
def logout(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    payload = decode_access_token(credentials.credentials)

    token_id = payload.get("jti")

    existing_token = db.query(RevokedToken).filter(
        RevokedToken.jti == token_id
    ).first()

    if existing_token:
        return {
            "message": "User already logged out"
        }

    expires_at = datetime.fromtimestamp(
        payload["exp"],
        tz=timezone.utc
    )

    revoked_token = RevokedToken(
        jti=token_id,
        expires_at=expires_at
    )

    db.add(revoked_token)
    db.commit()

    return {
        "message": "Logout successful",
        "user_id": current_user.id
    }
