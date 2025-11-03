from fastapi import APIRouter, Depends

from typing import (
    Annotated,
    Generator,
    Any,
)

from sqlalchemy.orm import Session

from certificados_app.db.session import get_db
from certificados_app.api.v1.models import (
    dto_supplier,
    dto_responses
)
from certificados_app.api.v1.services import supplier_service


router = APIRouter(
    prefix='/suppliers',
    tags=["v1/suppliers"]
)

@router.post(
    "/",
    response_model=dto_supplier.SupplierResponse,
    status_code=201,
    responses={
        400: {
            "description": "Bad Request",
            "model": dto_responses.Error404Response
        },
        409: {
            "description": "Conflict",
            "model": dto_responses.Error409Response
        },
        422: {
            "description": "Unprocessable Entity",
            "model": dto_responses.Error422Response
        }
    }
)
async def create_supplier(
    supplier_create: dto_supplier.SupplierCreate,
    session: Generator[Session, Any, None] = Depends(get_db)
):
    return supplier_service.create_supplier(
        supplier_create=supplier_create,
        session=session
    )

@router.get(
    "/",
    response_model=dto_responses.PaginatedResponse[dto_supplier.SupplierResponse],
    status_code=200,
    responses={
        422: {"description": "Unprocessable Entity", "model": dto_responses.Error422Response},
    },
)
async def get_suppliers(
    supplier_filter: Annotated[dto_supplier.SupplierFilter, Depends()],
    session: Annotated[Session, Depends(get_db)]
) -> dto_responses.PaginatedResponse[dto_supplier.SupplierResponse]:
    """
    Get Suppliers with  optional filtering
    All parameters should be passed as query parameters in the URL
    """
    return supplier_service.get_suppliers(
        supplier_filter=supplier_filter,
        session=session
    )

@router.get(
    "/{supplier_id}",
    response_model=dto_supplier.SupplierResponse,
    status_code=200,
    responses={
        404: {
            "description": "Log not found",
            "model": dto_responses.Error404Response
        },
        422: {
            "description": "Unprocessable Entity",
            "model": dto_responses.Error422Response
        }
    }
)
async def get_supplier_by_id(
    supplier_id: int,
    session: Generator[Session, Any, None] = Depends(get_db)
):
    return supplier_service.get_supplier_by_id(
        supplier_id,
        session
    )




