"""Register, login, and "who am I"."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import create_access_token, get_current_user, hash_password, verify_password
from app.database import get_db
from app.models import User
from app.schemas.user import Token, UserCreate, UserLogin, UserOut

# A router groups related routes, like Route::prefix()->group().
router = APIRouter(prefix="/api/auth", tags=["auth"])


# response_model filters the returned object through UserOut, so password_hash never leaks.
@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: Session = Depends(get_db)):
    email_taken = HTTPException(status_code=409, detail="Email already registered")

    if db.scalar(select(User).where(User.email == data.email)):
        raise email_taken

    user = User(name=data.name, email=data.email, password_hash=hash_password(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        # Two requests can pass the check above at once; the unique constraint catches it.
        db.rollback()
        raise email_taken
    db.refresh(user)  # reload to get the values the database filled in (id, created_at)
    return user


@router.post("/login", response_model=Token)
def login(data: UserLogin, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email))

    # Same message for both cases, so login does not say which one was wrong.
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    return Token(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user
