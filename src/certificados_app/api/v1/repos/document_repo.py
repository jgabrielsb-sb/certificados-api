from typing import Optional, Tuple, List

from sqlalchemy.orm import Session

from certificados_app.api.v1.models import dto_document
from certificados_app.db.schemas import (
    DocumentSchema,
)
from datetime import datetime, timezone

def create(
    document: dto_document.DocumentCreateRepo,
    session: Session,
) -> DocumentSchema:
    """
    Create a new document. If the referenced supplier or document type do not exist,
    create them on the fly based on supplier.cnpj and type.name.
    """
    now = datetime.now(timezone.utc)
    db_document = DocumentSchema(
        **document.model_dump(),
        created_at=now,
        updated_at=now
    )
    session.add(db_document)
    session.flush()
    return db_document

def get(
    document_filter: dto_document.DocumentFilter,
    session: Session,
) -> Tuple[List[DocumentSchema], int]:
    
    query = session.query(DocumentSchema)

    if document_filter.supplier_id:
        query = query.filter(
            DocumentSchema.supplier_id == document_filter.supplier_id
        )

    if document_filter.document_type_id:
        query = query.filter(
            DocumentSchema.document_type_id == document_filter.document_type_id
        )

    if document_filter.identifier:
        query = query.filter(
            DocumentSchema.identifier == document_filter.identifier
        )
    
    if document_filter.expiration_date:
        query = query.filter(
            DocumentSchema.expiration_date == document_filter.expiration_date
        )

    if document_filter.expiraton_date_start_date:
        query = query.filter(
            DocumentSchema.expiration_date >= document_filter.expiraton_date_start_date,
        )

    if document_filter.expiration_date_end_date:
        query = query.filter(
            DocumentSchema.expiration_date <= document_filter.expiration_date_end_date,
        )

    # Apply pagination
    total_items = query.count()
    offset = (document_filter.page - 1) * document_filter.limit
    query = query.offset(offset).limit(document_filter.limit)
    return query.all(), total_items
    
def get_by_id(
    document_id: int,
    session: Session,
) -> DocumentSchema:
    """
    Get a document by id.
    """
    return session.query(
        DocumentSchema
    ).filter(DocumentSchema.id == document_id).first()

def get_by_identifier(
    document_identifier: str,
    session: Session,
): 
    """
    Get a document by identifier
    """
    return session.query(
        DocumentSchema
    ).filter(DocumentSchema.identifier == document_identifier).first()




