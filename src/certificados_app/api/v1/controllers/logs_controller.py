from fastapi import APIRouter, Depends
from typing import List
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


@router.get(
    "/", 
    response_model=dto_responses.PaginatedResponse[dto_logs.LogResponse]
)
async def get_logs(
    log_filter: dto_logs.LogFilter,
    session: Generator[Session, Any, None] = Depends(get_db)
) -> dto_responses.PaginatedResponse[dto_logs.LogResponse]:
    return logs_service.get_logs(
        log_filter=log_filter, 
        session=session
    )


@router.get(
    "/{log_id}",
    response_model=dto_logs.LogResponse,
    responses={
        404: {
            "description": "Log not found",
            "model": dto_responses.ErrorResponse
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
