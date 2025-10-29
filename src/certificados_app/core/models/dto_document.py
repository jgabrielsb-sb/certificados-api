from enum import Enum

from pydantic import BaseModel
from .dto_supplier import Supplier

from datetime import date

class DocumentType(Enum):
    """
    The type of the document.
    """
    CERTIFICADO_CAIXA = "CERTIFICADO_CAIXA"

class Document(BaseModel):
    """
    The document model.
    """
    type: DocumentType
    supplier: Supplier

    identifier: str
    expiration_date: date


