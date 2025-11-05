from sqlalchemy.orm import declarative_base

from sqlalchemy import (
    Column, 
    Integer,
    DateTime,
    String,
    JSON,
    Any,
    ForeignKey,
    Date,
)
from sqlalchemy.orm import relationship

from datetime import datetime, date, timezone

Base = declarative_base()

class BaseSchema(Base):
    """
    The Base Schema for all the schemas.
    It defines some columns that are common to all the schemas.
    """
    __abstract__ = True

    id = Column[int](Integer, primary_key=True, index=True)
    created_at = Column[datetime](DateTime, default=datetime.now(timezone.utc))
    updated_at = Column[datetime](DateTime, default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc)) 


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
    
    request_id = Column[str](String, nullable=True) # the request id of the log
    status = Column[str](String, nullable=True) # the status of the log
    details = Column[dict[str, Any]](JSON, nullable=True) # the details of the log
    result = Column[Any](JSON, nullable=True) # the result of the log

class DocumentTypeSchema(BaseSchema):
    """
    The Document Type Schema for all the document types.
    It defines some columns that are common to all the document types.
    """
    __tablename__ = "document_types"

    name = Column[str](String, nullable=False, unique=True) # the name of the document type

    documents = relationship("DocumentSchema", back_populates="type")

class SupplierSchema(BaseSchema):
    """
    The Supplier Schema for all the suppliers.
    It defines some columns that are common to all the suppliers.
    """
    __tablename__ = "suppliers"

    cnpj = Column[str](String, nullable=False, unique=True) # the cnpj of the supplier

    documents = relationship("DocumentSchema", back_populates="supplier")

class DocumentSchema(BaseSchema):
    """
    The Document Schema for all the documents.
    It defines some columns that are common to all the documents.
    """
    __tablename__ = "documents"

    document_type_id = Column[int](Integer, ForeignKey("document_types.id"), nullable=False) # the id of the document type
    supplier_id = Column[int](Integer, ForeignKey("suppliers.id"), nullable=False) # the id of the supplier
    identifier = Column[str](String, nullable=False) # the identifier of the document
    expiration_date = Column[date](Date, nullable=False) # the expiration date of the document
    pdf_path = Column[str](String, nullable=False)

    supplier = relationship("SupplierSchema", back_populates="documents")
    type = relationship("DocumentTypeSchema", back_populates="documents")