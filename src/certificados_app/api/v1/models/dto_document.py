
from typing import Optional
from certificados_app.core.models.dto_document import Document

from pydantic import BaseModel, Field

from datetime import date

class DocumentCreate(Document):
    supplier_id: int = Field(..., description="supplier foreign key id")
    document_type_id: int = Field(..., description="document type foreign key id")
    base64_pdf: bytes = Field(..., description="Base64 data string of the pdf file")

class DocumentCreateRepo(Document):
    supplier_id: int = Field(..., description="supplier foreign key id")
    document_type_id: int = Field(..., description="document type foreign key id")
    pdf_path: str = Field(..., description="PDF file path")

class DocumentResponse(DocumentCreate):
    id: int

class DocumentFilter(BaseModel):
    supplier_id: Optional[int] = Field(
        None,
        description="Supplier id for filtering documents",
    )

    document_type_id: Optional[int] = Field(
        None,
        description="Document type id for filtering documents"
    )

    identifier: Optional[str] = Field(
        None,
        description="identifier of the document to filter documents",
    )
     
    expiration_date: Optional[date] = Field(
        None,
        description="expiration date of the document to filter"
    ) 
    
    expiraton_date_start_date: Optional[date] = Field(
        None,
        description="filter the documents that has expiration date smaller than this"
    )

    expiration_date_end_date: Optional[date] = Field(
        None,
        description="filter the documents that has expiration date greater than this"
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

