
from certificados_app.api.v1.models import (
    dto_document_type,
    dto_responses,
)
from certificados_app.api.v1.repos import document_type_repo

from sqlalchemy.orm import Session

from fastapi import HTTPException, status

from .exceptions import *


def create_supplier(
    supplier_create: dto_document_type.DocumentTypeCreate,
    session: Session
) -> dto_document_type.DocumentTypeResponse:
    """
    Create a new supplier
    Arguments:
        supplier_create: The supplier to create
        session: The database session
    Returns:
        The created supplier
    """
    supplier_db = document_type_repo.create(supplier_create, session)
    supplier_response = dto_document_type.DocumentTypeResponse(**supplier_db.__dict__)
    return supplier_response

def get_document_type(
    supplier_filter: dto_document_type.DocumentTypeFilter,
    session: Session
) -> dto_responses.PaginatedResponse[dto_document_type.DocumentTypeResponse]:
    document_type_db, total_items = document_type_repo.get(supplier_filter, session)
    document_type_response = [dto_document_type.DocumentTypeResponse(**supplier.__dict__) for supplier in document_type_db]
    
    total_pages = max(1, (total_items + supplier_filter.limit - 1) // supplier_filter.limit)
    meta = dto_responses.PageMeta(
        page=supplier_filter.page,
        per_page=supplier_filter.limit,
        total_items=total_items,
        total_pages=total_pages,
        has_next=supplier_filter.page < total_pages,
        has_previous=supplier_filter.page > 1,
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