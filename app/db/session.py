from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.pool import QueuePool, NullPool
from sqlalchemy.engine import Engine
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# Connection pool configuration
connect_args = {}
poolclass = QueuePool

if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
    poolclass = NullPool  # SQLite doesn't support connection pooling
else:
    # PostgreSQL connection pool settings for scalability
    connect_args = {
        "connect_timeout": 10,
        "application_name": "attendance_api",
        "options": "-c statement_timeout=30000"  # 30 second query timeout
    }

# Create engine with connection pooling
engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    poolclass=poolclass,
    pool_size=settings.DB_POOL_SIZE if not settings.DATABASE_URL.startswith("sqlite") else None,
    max_overflow=settings.DB_MAX_OVERFLOW if not settings.DATABASE_URL.startswith("sqlite") else None,
    pool_timeout=settings.DB_POOL_TIMEOUT if not settings.DATABASE_URL.startswith("sqlite") else None,
    pool_recycle=settings.DB_POOL_RECYCLE if not settings.DATABASE_URL.startswith("sqlite") else None,
    echo=settings.DB_ECHO,
    future=True,  # Use SQLAlchemy 2.0 style
)

# Session factory - using scoped_session for thread safety
SessionLocal = scoped_session(
    sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
        expire_on_commit=False  # Better for read-heavy workloads
    )
)

# Connection pool event listeners for monitoring
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    """Set SQLite pragmas for better performance"""
    if settings.DATABASE_URL.startswith("sqlite"):
        try:
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA journal_mode=WAL")  # Write-Ahead Logging
            cursor.execute("PRAGMA synchronous=NORMAL")  # Balance between safety and speed
            cursor.close()
        except Exception:
            pass  # Ignore if pragmas fail (e.g., not SQLite)

@event.listens_for(Engine, "checkout")
def receive_checkout(dbapi_conn, connection_record, connection_proxy):
    """Log connection checkout for monitoring"""
    if settings.DB_ECHO:
        logger.debug(f"Connection checked out from pool: {id(dbapi_conn)}")

@event.listens_for(Engine, "checkin")
def receive_checkin(dbapi_conn, connection_record):
    """Log connection checkin for monitoring"""
    if settings.DB_ECHO:
        logger.debug(f"Connection returned to pool: {id(dbapi_conn)}")
