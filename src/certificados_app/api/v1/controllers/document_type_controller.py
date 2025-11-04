from fastapi import APIRouter, Depends
from typing import List, Annotated
from typing import Generator
from typing import Any

from sqlalchemy.orm import Session

from certificados_app.api.v1.models import (
    dto_responses,
    dto_document_type
)
from certificados_app.api.v1.services import (
    document_type_service
)
from certificados_app.db.session import get_db

router = APIRouter(
    prefix="/document-types",
    tags=["v1/document-types"],
)
@router.post(
    "/",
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
async def create_document_type(
    document_type_create: dto_document_type.DocumentTypeCreate,
    session: Generator[Session, Any, None] = Depends(get_db)
) -> dto_document_type.DocumentTypeResponse:
    return document_type_service.create_document_type(
        document_type_create,
        session
    )

@router.get(
    "",
    response_model=dto_responses.PaginatedResponse[dto_document_type.DocumentTypeResponse],
    status_code=200,
    summary="Get document types with optional filters",
    responses={
        404: {"description": "Document type not found", "model": dto_responses.Error404Response},
        422: {"description": "Unprocessable Entity", "model": dto_responses.Error422Response},
    },
)
async def get_document_types(
    document_type_filter: Annotated[dto_document_type.DocumentTypeFilter, Depends()],   # ← query → model
    session: Annotated[Session, Depends(get_db)],
) -> dto_responses.PaginatedResponse[dto_document_type.DocumentTypeResponse]:
    """
    Get document types with optional filtering.
    All parameters should be passed as query parameters in the URL.
    """
    return document_type_service.get_document_type(
        document_type_filter=document_type_filter, 
        session=session
    )

@router.get(
    "/{document_type_id}",
    response_model=dto_document_type.DocumentTypeResponse,
    status_code=200,
    summary="Get document type by id",
    responses={
        404: {"description": "Document type not found", "model": dto_responses.Error404Response},
    },
)
async def get_document_type_by_id(
    document_type_id: int,
    session: Annotated[Session, Depends(get_db)],
) -> dto_document_type.DocumentTypeResponse:
    return document_type_service.get_document_type_by_id(
        document_type_id=document_type_id,
        session=session
    )

