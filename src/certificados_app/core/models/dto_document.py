from enum import Enum

from pydantic import BaseModel
from .dto_supplier import Supplier

from datetime import date

class DocumentType(BaseModel):
    name: str

class Document(BaseModel):
    """
    The document model.
    """
    type: DocumentType
    supplier: Supplier

    identifier: str
    expiration_date: date


