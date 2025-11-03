from certificados_app.api.v1.models import (
    dto_document,
    dto_responses
)

from certificados_app.api.v1.services import (
    document_type_service,
    supplier_service,
)

from certificados_app.api.v1.repos import (
    document_repo
)

from sqlalchemy.orm import Session

from certificados_app.api.v1.services.exceptions import NotFoundException

def create_document(
    document_create: dto_document.DocumentCreate,
    session: Session,
) -> dto_document.DocumentResponse:
    # check if the supplier id exists; 
    # will raise NotFoundException if not
    supplier_id = document_create.supplier_id
    supplier_service.get_supplier_by_id(supplier_id, session)

    # check if the document type exists;
    # will raise NotFoundException if not
    document_type_id = document_create.document_type_id
    document_type_service.get_document_type_by_id(document_type_id, session)

    document_db = document_repo.create(document_create, session)
    document_dto = dto_document.DocumentResponse(
        **document_db.__dict__
    )
    session.commit()
    return document_dto

def get_documents(
    document_filter: dto_document.DocumentFilter,
    session: Session,
) -> dto_responses.PaginatedResponse[dto_document.DocumentResponse]:
   
    documents_db, total_items = document_repo.get(
        document_filter,
        session
    )

    documents_dto = [
        dto_document.DocumentResponse(**document_db.__dict__)
        for document_db in documents_db
    ]

    total_pages = max(1, (total_items + document_filter.limit - 1) // document_filter.limit)
    meta = dto_responses.PageMeta(
        page=document_filter.page,
        per_page=document_filter.limit,
        total_items=total_items,
        total_pages=total_pages,
        has_next=document_filter.page < total_pages,
        has_previous=document_filter.page > 1,
    )

    return dto_responses.PaginatedResponse(
        data=documents_dto, 
        meta=meta
    )

def get_document_by_id(
    document_id: int,
    session: Session,
):
    document_db = document_repo.get_by_id(document_id, session)

    if not document_db:
        raise NotFoundException(
            resource="id",
            identifier=document_id,
            object="document"
        )

    document_dto = dto_document.DocumentResponse(
        **document_db.__dict__
    )

    return document_dto

