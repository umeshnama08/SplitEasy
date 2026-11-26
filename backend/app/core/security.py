"""Password hashing, JWT tokens, and the "who is logged in?" dependency."""

from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User

JWT_ALGORITHM = "HS256"
# bcrypt only handles this many bytes; version 5 raises an error for longer input.
BCRYPT_MAX_BYTES = 72

# Reads the token from the "Authorization: Bearer <token>" header and returns 401 if
# there is none. tokenUrl only tells the API docs where tokens come from.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def hash_password(password: str) -> str:
    # Like Hash::make(). The random salt is stored inside the resulting hash.
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    # Like Hash::check().
    if len(password.encode()) > BCRYPT_MAX_BYTES:
        return False
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),  # "subject": who the token is for; must be a string
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_expire_minutes),
    }
    # The token is signed, not encrypted: anyone can read it, so put no secrets in it.
    return jwt.encode(payload, settings.jwt_secret, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> int:
    """Return the user id in the token. Raises jwt.InvalidTokenError if it is not valid."""
    payload = jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[JWT_ALGORITHM],  # always fix the algorithm; never trust the token's header
        options={"require": ["sub", "exp"]},
    )
    return int(payload["sub"])


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Protect a route by adding `user: User = Depends(get_current_user)`.

    Similar to Laravel's auth middleware plus auth()->user().
    """
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        user_id = decode_access_token(token)
    except (jwt.InvalidTokenError, ValueError):
        raise unauthorized

    user = db.get(User, user_id)  # like User::find()
    if user is None:
        raise unauthorized
    return user
