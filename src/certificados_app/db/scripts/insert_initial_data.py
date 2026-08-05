from certificados_app.api.v1.models import dto_document_type

from certificados_app.api.v1.services import document_type_service

from certificados_app.db.schemas import DocumentTypeSchema

from certificados_app.db.session import session_maker

DOCUMENT_TYPES_TO_INSERT = [
    dto_document_type.DocumentTypeCreate(
        name="Certidão Negativa Estadual"
    ),
    dto_document_type.DocumentTypeCreate(
        name="Certidão Negativa Municipal"
    ),
    dto_document_type.DocumentTypeCreate(
        name="Certidão Negativa FGTS"
    ),
]

if __name__ == "__main__":
    session = session_maker()
    existing_names = {
        name for (name,) in session.query(DocumentTypeSchema.name).all()
    }

    for document_type in DOCUMENT_TYPES_TO_INSERT:
        if document_type.name in existing_names:
            continue
        document_type_service.create_document_type(document_type, session)