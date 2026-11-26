"""Request and response shapes for users and auth."""

from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator

from app.core.security import BCRYPT_MAX_BYTES

# Annotated adds extra rules to a type. EmailStr checks the format, then we lowercase it
# so "A@x.com" and "a@x.com" are the same account.
Email = Annotated[EmailStr, AfterValidator(str.lower)]


# FastAPI validates the request body against this class and returns 422 if it fails,
# much like a Laravel Form Request.
class UserCreate(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    email: Email
    password: str = Field(min_length=6)

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt(cls, value: str) -> str:
        # Counted in bytes: non-English characters take more than one byte each.
        if len(value.encode()) > BCRYPT_MAX_BYTES:
            raise ValueError(f"Password must be at most {BCRYPT_MAX_BYTES} bytes")
        return value


class UserLogin(BaseModel):
    email: Email
    password: str


# Only the fields listed here are sent to the client, like an API Resource.
class UserOut(BaseModel):
    # from_attributes lets Pydantic read from a SQLAlchemy object, not just a dict.
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
