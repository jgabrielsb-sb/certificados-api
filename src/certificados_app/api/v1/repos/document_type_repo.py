from certificados_app.api.v1.models import dto_document_type
from certificados_app.db.schemas import DocumentTypeSchema

from sqlalchemy.orm import Session

from typing import Tuple, List
from datetime import datetime, timezone

def create(
    document_type_create: dto_document_type.DocumentTypeCreate,
    session: Session
) -> dto_document_type.DocumentTypeResponse:
    now = datetime.now(timezone.utc)
    db_document_type = DocumentTypeSchema(
        **document_type_create.model_dump(),
        created_at=now,
        updated_at=now
    )
    session.add(db_document_type)
    session.flush()
    return db_document_type

def get(
    document_type_filter: dto_document_type.DocumentTypeFilter,
    session: Session,
) -> Tuple[List[DocumentTypeSchema], int]:
    
    query = session.query(DocumentTypeSchema)

    if document_type_filter.name:
        print("entrou")
        query = query.filter(
            DocumentTypeSchema.name.ilike(
                f"%{document_type_filter.name}%"
            )
        )

    total_items = query.count()
    offset = (document_type_filter.page - 1) * document_type_filter.limit
    query = query.offset(offset).limit(document_type_filter.limit)
    return query.all(), total_items

def get_by_id(
    document_type_id: int,
    session: Session,
) -> Tuple[List[DocumentTypeSchema], int]:
    return session.query(DocumentTypeSchema).filter(
        DocumentTypeSchema.id == document_type_id
    ).first()



