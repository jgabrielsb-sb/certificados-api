
from certificados_app.core.models.dto_document_type import DocumentType

from typing import Optional

from pydantic import (
    BaseModel, 
    Field
)

class DocumentTypeCreate(DocumentType):
    pass

class DocumentTypeResponse(DocumentType):
    id: int

class DocumentTypeFilter(BaseModel):
    name: Optional[str] = Field(
        None,
        description="Filter document type by name",
        examples=["Certificado Caixa"]
    )

    page: Optional[int] = Field(
        1,
        ge=1,
        description="Page number for pagination (starts at 1)",
        examples=[1, 2, 3]
    )
    
    limit: Optional[int] = Field(
        10,
        ge=1,
        le=100,
        description="Number of items per page (max 100)",
        examples=[10, 20, 50]
    )
