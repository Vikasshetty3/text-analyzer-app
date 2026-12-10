from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class ErrorResponse(BaseModel):
    """Standard error response payload."""

    detail: str = Field(..., examples=["Invalid email or password"])


class ValidationErrorItem(BaseModel):
    """Single field validation error."""

    field: str = Field(..., examples=["body -> texts"])
    message: str = Field(..., examples=["List should have at least 10 items after validation"])


class ValidationErrorResponse(BaseModel):
    """Validation error response payload returned on 422 responses."""

    detail: str = Field(default="Validation failed", examples=["Validation failed"])
    errors: list[ValidationErrorItem]


class UserSignupRequest(BaseModel):
    """Payload for registering a new user account."""

    email: EmailStr = Field(..., examples=["alice@example.com"])
    password: str = Field(
        ...,
        min_length=8,
        max_length=72,
        description="Password between 8 and 72 characters (bcrypt limit).",
        examples=["StrongPass123!"],
    )

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("password")
    @classmethod
    def validate_password_bytes(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password must not exceed 72 bytes.")
        if not value.strip():
            raise ValueError("Password cannot be blank.")
        return value


class UserLoginRequest(BaseModel):
    """Payload for authenticating an existing user."""

    email: EmailStr = Field(..., examples=["alice@example.com"])
    password: str = Field(..., min_length=1, max_length=72, examples=["StrongPass123!"])

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip().lower()
        return value


class UserResponse(BaseModel):
    """Public representation of a user."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., examples=[1])
    email: EmailStr = Field(..., examples=["alice@example.com"])
    created_at: datetime


class TokenResponse(BaseModel):
    """JWT access token response returned on signup or login."""

    access_token: str
    token_type: str = Field(default="bearer", examples=["bearer"])
    expires_in: int = Field(..., description="Token lifetime in seconds", examples=[3600])
    user: UserResponse


class LogoutResponse(BaseModel):
    """Confirmation payload after logging out."""

    message: str = Field(default="Successfully logged out", examples=["Successfully logged out"])
