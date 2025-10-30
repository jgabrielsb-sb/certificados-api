
from certificados_app.core.models.dto_document_type import DocumentType

class DocumentTypeCreate(DocumentType):
    pass

class DocumentTypeResponse(DocumentType):
    id: int
