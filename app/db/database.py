"""Database engine, session va Base class."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import settings


connect_args = {}
if "sqlite" in settings.DATABASE_URL:
    connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Barcha modellar shu klassdan meros oladi."""
    pass


def get_db():
    """FastAPI dependency injection uchun."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
