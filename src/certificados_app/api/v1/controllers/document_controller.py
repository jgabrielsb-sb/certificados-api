from fastapi import APIRouter, Depends
from typing import List, Annotated
from typing import Generator
from typing import Any

from sqlalchemy.orm import Session

from certificados_app.api.v1.models import (
    dto_responses,
    dto_document
)
from certificados_app.api.v1.services import (
    document_service
)
from certificados_app.db.session import get_db

router = APIRouter(
    prefix="/documents",
    tags=["v1/documents"],
)
@router.post(
    "/",
    status_code=201,
    responses={
        404: {
            "description": "Not found: if supplier or document_type is not found",
            "model": dto_responses.Error404Response
        },
        422: {
            "description": "Unprocessable Entity",
            "model": dto_responses.Error422Response
        }
    }
)
async def create_document(
    document_create: dto_document.DocumentCreate,
    session: Generator[Session, Any, None] = Depends(get_db)
) -> dto_document.DocumentResponse:
    return document_service.create_document(
        document_create,
        session
    )

@router.get(
    "",
    response_model=dto_responses.PaginatedResponse[dto_document.DocumentResponse],
    status_code=200,
    summary="Get documents with optional filters",
    responses={
        404: {"description": "Document not found", "model": dto_responses.Error404Response},
        422: {"description": "Unprocessable Entity", "model": dto_responses.Error422Response},
    },
)
async def get_documents(
    document_filter: Annotated[dto_document.DocumentFilter, Depends()],   # ← query → model
    session: Annotated[Session, Depends(get_db)],
) -> dto_responses.PaginatedResponse[dto_document.DocumentResponse]:
    """
    Get documents with optional filtering.
    All parameters should be passed as query parameters in the URL.
    """
    return document_service.get_documents(
        document_filter=document_filter, 
        session=session
    )

@router.get(
    "/{document_id}",
    response_model=dto_document.DocumentResponse,
    status_code=200,
    summary="Get document by id",
    responses={
        404: {"description": "Document not found", "model": dto_responses.Error404Response},
    },
)
async def get_document_by_id(
    document_id: int,
    session: Annotated[Session, Depends(get_db)],
) -> dto_document.DocumentResponse:
    return document_service.get_document_by_id(
        document_id=document_id,
        session=session
    )