"""
Database connection and session management.
Uses SQLAlchemy ORM with SQLite backend.
"""
import os
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.pool import StaticPool


# Base class for all ORM models
class Base(DeclarativeBase):
    pass


# Database file path — stored next to the package root
_DB_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data")
os.makedirs(_DB_DIR, exist_ok=True)
DB_PATH = os.path.join(_DB_DIR, "sarbondhu.db")
DB_URL = f"sqlite:///{os.path.abspath(DB_PATH)}"

# Create engine with foreign key enforcement
engine = create_engine(
    DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
    echo=False,
)


@event.listens_for(engine, "connect")
def _set_sqlite_pragma(dbapi_conn, _):
    """Enable SQLite foreign key constraints on every new connection."""
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


# Session factory
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_session():
    """Return a new SQLAlchemy session. Caller is responsible for closing it."""
    return SessionLocal()


def init_db():
    """Create all tables if they do not exist yet."""
    from sar_bondhu.models import (  # noqa: F401 – side-effect import
        admin, dealer, fertilizer, dealer_stock, sale,
        crop_recommendation, activity_log,
    )
    Base.metadata.create_all(bind=engine)
