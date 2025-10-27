from sqlalchemy.orm import declarative_base

from sqlalchemy import (
    Column, 
    Integer,
    DateTime,
    String,
    JSON,
    Any,
)

from datetime import datetime

Base = declarative_base()

class BaseSchema(Base):
    """
    The Base Schema for all the schemas.
    It defines some columns that are common to all the schemas.
    """
    __abstract__ = True

    id = Column[int](Integer, primary_key=True, index=True)
    created_at = Column[datetime](DateTime, default=datetime.now)
    updated_at = Column[datetime](DateTime, default=datetime.now, onupdate=datetime.now) 


class LogSchema(BaseSchema):
    """
    The Log Schema for all the logs.
    It defines some columns that are common to all the logs.
    """
    __tablename__ = "logs"
    
    timestamp = Column[datetime](DateTime, nullable=False) # the timestamp of the log

    facility = Column[str](String, nullable=False) # the name of the facility that generated the log
    event_name = Column[str](String, nullable=False) # the name of the event that generated the log
    level = Column[str](String, nullable=False) # the level of the log
    message = Column[str](String, nullable=False) # the message of the log

    status = Column[str](String, nullable=True) # the status of the log
    details = Column[dict[str, Any]](JSON, nullable=True) # the details of the log
    result = Column[Any](JSON, nullable=True) # the result of the log