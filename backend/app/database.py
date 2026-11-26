"""Database setup with SQLAlchemy 2.0."""

from collections.abc import Generator

from sqlalchemy import MetaData, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

# The engine manages a pool of database connections. Creating it does not connect yet.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,  # replace dead connections, e.g. after the database restarts
    connect_args={"connect_timeout": 5},  # seconds; don't hang if the database is unreachable
)

# A session is one "unit of work": you query and change objects, then commit.
# Unlike Eloquent's save(), nothing is stored until you call session.commit().
SessionLocal = sessionmaker(bind=engine, autoflush=False)


# All models will inherit from Base, so SQLAlchemy and Alembic know about their tables.
class Base(DeclarativeBase):
    # Predictable constraint and index names, so later migrations can refer to them.
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(table_name)s_%(column_0_name)s",
            "uq": "uq_%(table_name)s_%(column_0_N_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )


def get_db() -> Generator[Session, None, None]:
    """Dependency that gives a route its own database session.

    FastAPI runs the code up to `yield`, passes the session to the route,
    and runs the rest after the request. The `with` block closes the session.
    """
    with SessionLocal() as db:
        yield db
