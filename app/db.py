"""Database session and base."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import get_settings

Base = declarative_base()
engine = None
SessionLocal = None


def _init():
    global engine, SessionLocal
    if SessionLocal is not None:
        return
    settings = get_settings()
    if not settings.database_url:
        raise ValueError("DATABASE_URL is not set")
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    _init()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
