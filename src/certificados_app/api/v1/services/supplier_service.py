
from certificados_app.api.v1.models import (
    dto_supplier,
    dto_responses,
)
from certificados_app.api.v1.repos import supplier_repo

from sqlalchemy.orm import Session

from fastapi import HTTPException, status

from .exceptions import *


def create_supplier(
    supplier_create: dto_supplier.SupplierCreate,
    session: Session
) -> dto_supplier.SupplierResponse:
    """
    Create a new supplier
    Arguments:
        supplier_create: The supplier to create
        session: The database session
    Returns:
        The created supplier
    """
    # check if the supplier already exists;
    # will raise NotFoundException if not
    supplier_db = supplier_repo.get_supplier_by_cnpj(supplier_create.cnpj, session)
    if supplier_db:
        raise ConflictException(
            resource="cnpj",
            identifier=supplier_create.cnpj,
            object="supplier",
        )
        
    supplier_db = supplier_repo.create(supplier_create, session)
    supplier_response = dto_supplier.SupplierResponse(**supplier_db.__dict__)
    session.commit()
    return supplier_response

def get_suppliers(
    supplier_filter: dto_supplier.SupplierFilter,
    session: Session
) -> dto_responses.PaginatedResponse[dto_supplier.SupplierResponse]:
    suppliers_db, total_items = supplier_repo.get(supplier_filter, session)
    suppliers_response = [dto_supplier.SupplierResponse(**supplier.__dict__) for supplier in suppliers_db]
    
    total_pages = max(1, (total_items + supplier_filter.limit - 1) // supplier_filter.limit)
    meta = dto_responses.PageMeta(
        page=supplier_filter.page,
        per_page=supplier_filter.limit,
        total_items=total_items,
        total_pages=total_pages,
        has_next=supplier_filter.page < total_pages,
        has_previous=supplier_filter.page > 1,
    )

    return dto_responses.PaginatedResponse(data=suppliers_response, meta=meta)
    
def get_supplier_by_id(
    supplier_id: int,
    session: Session
) -> dto_supplier.SupplierResponse:
    supplier_db = supplier_repo.get_by_id(supplier_id, session)

    if not supplier_db:
        raise NotFoundException(
            resource="id",
            identifier=str(supplier_id),
            object="supplier",
        )

    supplier_response = dto_supplier.SupplierResponse(**supplier_db.__dict__)
    return supplier_response