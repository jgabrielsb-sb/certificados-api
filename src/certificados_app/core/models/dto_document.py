from enum import Enum

from datetime import date

from pydantic import BaseModel

from .dto_supplier import Supplier
from .dto_document_type import DocumentType

class Document(BaseModel):
    """
    The document model.
    """
    type: DocumentType
    supplier: Supplier

    identifier: str
    expiration_date: date


