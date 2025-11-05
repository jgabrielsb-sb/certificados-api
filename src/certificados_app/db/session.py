from typing import (
    Generator, 
    Any,
)
from sqlalchemy import create_engine

from sqlalchemy.orm import (
    sessionmaker, 
    Session,
)

from certificados_app.core.config import settings
from certificados_app.db.schemas.schemas import Base

# Create SQLAlchemy engine
engine = create_engine(
    settings.DB_URL_WITH_LIBRARY,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10
)

# Create session factory
session_maker = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_db() -> None:
    """
    Creates the database tables by calling `Base.metadata.create_all(engine)`.
    """
    Base.metadata.create_all(engine)


def get_db() -> Generator[Session, Any, None]:
    """
    Returns a generator that yields a SQLAlchemy session. This session should be used for all database interactions within the current request context.
    """
    with session_maker() as session:
        try:
            yield session
        finally:
            session.close()



