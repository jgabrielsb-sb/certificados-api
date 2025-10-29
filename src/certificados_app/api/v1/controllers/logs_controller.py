from fastapi import APIRouter, Depends
from typing import List, Annotated
from typing import Generator
from typing import Any

from sqlalchemy.orm import Session

from certificados_app.api.v1.models import (
    dto_logs, 
    dto_responses,
)

from certificados_app.db.session import get_db
from certificados_app.api.v1.services import logs_service

router = APIRouter(
    prefix="/logs",
    tags=["v1/logs"],
)

@router.post(
    "/",
    response_model=dto_logs.LogResponse,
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
    log_create: dto_logs.LogCreate,
    session: Generator[Session, Any, None] = Depends(get_db)
) -> dto_logs.LogResponse:
    return logs_service.create_log(
        log_create=log_create,
        session=session
    )


@router.get(
    "",
    response_model=dto_responses.PaginatedResponse[dto_logs.LogResponse],
    status_code=200,
    summary="Get logs with optional filters",
    description="""
    Retrieve logs with optional filtering and pagination.
    
    **Date Parameters:**
    - `start_date`: ISO 8601 format datetime (e.g., `2025-10-29T15:09:09.076Z` or `2025-10-29T15:09:09`)
    - `end_date`: ISO 8601 format datetime (e.g., `2025-10-29T15:09:09.076Z` or `2025-10-29T15:09:09`)
    
    **Example Query:**
    ```
    GET /api/v1/logs/?start_date=2025-10-29T15:09:09.076Z&end_date=2025-10-29T16:09:09.076Z&level=INFO&page=1&limit=10
    ```
    
    All filter parameters are optional. You can combine multiple filters together.
    """,
    responses={
        404: {"description": "Log not found", "model": dto_responses.Error404Response},
        422: {"description": "Unprocessable Entity", "model": dto_responses.Error422Response},
    },
)
async def get_logs(
    log_filter: Annotated[dto_logs.LogFilter, Depends()],   # ← query → model
    session: Annotated[Session, Depends(get_db)],
) -> dto_responses.PaginatedResponse[dto_logs.LogResponse]:
    """
    Get logs with optional filtering.
    
    All parameters should be passed as query parameters in the URL.
    """
    return logs_service.get_logs(log_filter=log_filter, session=session)

@router.get(
    "/{log_id}",
    response_model=dto_logs.LogResponse,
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
async def get_log(
    log_id: int, 
    session: Generator[Session, Any, None] = Depends(get_db)
) -> dto_logs.LogResponse:
    return logs_service.get_log_by_id(
        log_id=log_id,
        session=session
    )
