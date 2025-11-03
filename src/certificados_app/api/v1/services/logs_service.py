
from typing import List

from certificados_app.api.v1.models import (
    dto_logs,
    dto_responses,
)
from certificados_app.api.v1.repos import logs_repo

from sqlalchemy.orm import Session

from fastapi import HTTPException, status

from .exceptions import *

def create_log(
    log_create: dto_logs.LogCreate,
    session: Session,
) -> dto_logs.LogResponse:
    log_db = logs_repo.create(
        log_create,
        session
    )
    log_response = dto_logs.LogResponse(**log_db.__dict__)  
    session.commit()
    return log_response

def get_logs(
    log_filter: dto_logs.LogFilter,
    session: Session
) -> dto_responses.PaginatedResponse[dto_logs.LogResponse]:
    logs_db, total_items = logs_repo.get(log_filter, session)
    logs_response = [dto_logs.LogResponse(**log.__dict__) for log in logs_db]
    
    total_pages = max(1, (total_items + log_filter.limit - 1) // log_filter.limit)
    meta = dto_responses.PageMeta(
        page=log_filter.page,
        per_page=log_filter.limit,
        total_items=total_items,
        total_pages=total_pages,
        has_next=log_filter.page < total_pages,
        has_previous=log_filter.page > 1,
    )

    return dto_responses.PaginatedResponse(data=logs_response, meta=meta)
    
def get_log_by_id(
    log_id: int,
    session: Session
) -> dto_logs.LogResponse:
    log_db = logs_repo.get_by_id(log_id, session)

    if not log_db:
        raise NotFoundException(
            resource="id",
            identifier=str(log_id),
            object="log"
        )

    log_response = dto_logs.LogResponse(**log_db.__dict__)
    return log_response

