from fastapi import APIRouter, Depends

from typing import (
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
        422: {
            "description": "Unprocessable Entity",
            "model": dto_responses.Error422Response
        }
    }
)
async def create_log(
    supplier_create: dto_supplier.SupplierCreate,
    session: Generator[Session, Any, None] = Depends(get_db)
):
    return supplier_service.create_supplier(
        supplier_create=supplier_create,
        session=session
    )




