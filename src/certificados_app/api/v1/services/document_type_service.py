
from certificados_app.api.v1.models import (
    dto_document_type,
    dto_responses,
)
from certificados_app.api.v1.repos import document_type_repo

from sqlalchemy.orm import Session

from fastapi import HTTPException, status

from .exceptions import *


def create_document_type(
    document_type_create: dto_document_type.DocumentTypeCreate,
    session: Session
) -> dto_document_type.DocumentTypeResponse:
    """
    Create a new document type
    Arguments:
        document_type_create: The document type to create
        session: The database session
    Returns:
        The created document type
    """
    document_type_db = document_type_repo.create(document_type_create, session)
    document_type_response = dto_document_type.DocumentTypeResponse(**document_type_db.__dict__)
    session.commit()
    return document_type_response

def get_document_type(
    document_type_filter: dto_document_type.DocumentTypeFilter,
    session: Session
) -> dto_responses.PaginatedResponse[dto_document_type.DocumentTypeResponse]:
    document_type_db, total_items = document_type_repo.get(document_type_filter, session)
    document_type_response = [dto_document_type.DocumentTypeResponse(**document_type.__dict__) for document_type in document_type_db]
    
    total_pages = max(1, (total_items + document_type_filter.limit - 1) // document_type_filter.limit)
    meta = dto_responses.PageMeta(
        page=document_type_filter.page,
        per_page=document_type_filter.limit,
        total_items=total_items,
        total_pages=total_pages,
        has_next=document_type_filter.page < total_pages,
        has_previous=document_type_filter.page > 1,
    )

    return dto_responses.PaginatedResponse(data=document_type_response, meta=meta)
    
def get_document_type_by_id(
    document_type_id: int,
    session: Session
) -> dto_document_type.DocumentTypeResponse:
    document_type_db = document_type_repo.get_by_id(document_type_id, session)

    if not document_type_db:
        raise NotFoundException(
            resource="id",
            identifier=str(document_type_id),
            object="document_type"
        )

    document_type_response = dto_document_type.DocumentTypeResponse(**document_type_db.__dict__)
    return document_type_response