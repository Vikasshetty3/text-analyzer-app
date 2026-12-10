from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    get_current_token_payload,
    get_current_user,
    hash_password,
    verify_password,
)
from app.models.revoked_token import RevokedToken
from app.models.user import User
from app.schemas.auth import (
    ErrorResponse,
    LogoutResponse,
    TokenResponse,
    UserLoginRequest,
    UserResponse,
    UserSignupRequest,
    ValidationErrorResponse,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/signup",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Creates a new user account with a bcrypt-hashed password and issues a JWT access token.",
    responses={
        400: {"model": ErrorResponse, "description": "Email is already registered"},
        422: {"model": ValidationErrorResponse, "description": "Validation error"},
    },
)
def signup(payload: UserSignupRequest, db: Session = Depends(get_db)) -> TokenResponse:
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists.",
        )

    user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists.",
        ) from exc
    db.refresh(user)

    settings = get_settings()
    token, _, _ = create_access_token(user_id=user.id, email=user.email)
    return TokenResponse(
        access_token=token,
        expires_in=settings.jwt_access_token_expire_minutes * 60,
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Log in with email and password",
    description="Authenticates user credentials and returns a JWT bearer access token.",
    responses={
        401: {"model": ErrorResponse, "description": "Invalid email or password"},
        422: {"model": ValidationErrorResponse, "description": "Validation error"},
    },
)
def login(payload: UserLoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.query(User).filter(User.email == payload.email).first()
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    settings = get_settings()
    token, _, _ = create_access_token(user_id=user.id, email=user.email)
    return TokenResponse(
        access_token=token,
        expires_in=settings.jwt_access_token_expire_minutes * 60,
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/logout",
    response_model=LogoutResponse,
    status_code=status.HTTP_200_OK,
    summary="Log out and revoke current JWT",
    description="Revokes the active JWT access token so it can no longer be used for authenticated requests.",
    responses={
        401: {"model": ErrorResponse, "description": "Missing, invalid, or already revoked token"},
    },
)
def logout(
    token_payload: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
) -> LogoutResponse:
    jti = token_payload["jti"]
    exp_ts = token_payload.get("exp")
    expires_at = (
        datetime.fromtimestamp(exp_ts, tz=timezone.utc)
        if exp_ts is not None
        else datetime.now(timezone.utc)
    )

    existing = db.query(RevokedToken).filter(RevokedToken.jti == jti).first()
    if existing is None:
        db.add(RevokedToken(jti=jti, expires_at=expires_at))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()

    return LogoutResponse(message="Successfully logged out.")


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current authenticated user",
    responses={
        401: {"model": ErrorResponse, "description": "Unauthorized"},
    },
)
def me(current_user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse.model_validate(current_user)
