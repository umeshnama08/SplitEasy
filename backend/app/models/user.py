from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

# Imported only for editors and type checkers; this avoids circular imports at runtime.
if TYPE_CHECKING:
    from app.models.group import GroupMember


class User(Base):
    __tablename__ = "users"

    # Mapped[int] gives the Python type; mapped_column() adds database details.
    # A type without "| None" means the column is NOT NULL.
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    # Unique is case-sensitive in PostgreSQL, so lowercase emails before saving.
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))  # never the plain password
    # server_default means the database fills in the value.
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # relationship() is like hasMany/belongsTo. It adds no column; the ForeignKey does that.
    # back_populates names the matching attribute on the other model.
    memberships: Mapped[list["GroupMember"]] = relationship(back_populates="user")
