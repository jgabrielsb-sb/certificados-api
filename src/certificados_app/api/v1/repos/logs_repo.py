from typing import List
from datetime import datetime

from certificados_app.api.v1.models import dto_logs

from certificados_app.db.schemas import LogSchema
from sqlalchemy.orm import Session

def create(
    log: dto_logs.LogCreate,
    session: Session
) -> dto_logs.LogResponse:
    """
    Create a new log
    Arguments:
        log: The log to create
    """
    db_log = LogSchema(
        **log.model_dump()
    )
    session.add(db_log)
    session.flush()
    session.commit()
    return db_log

def get(
    log_filter: dto_logs.LogFilter,
    session: Session
) -> List[dto_logs.LogResponse]:
    """
    Get all logs based on the filter
    Arguments:
        log_filter: The filter to apply to the logs
        session: Database session
    Returns:
        A list of logs
    """
    query = session.query(LogSchema)

    if log_filter.start_date:
        query = query.filter(
            LogSchema.timestamp >= log_filter.start_date,
        )

    if log_filter.end_date:
        query = query.filter(
            LogSchema.timestamp <= log_filter.end_date,
        )

    if log_filter.level:
        query = query.filter(
            LogSchema.level == log_filter.level.value,
        )

    if log_filter.status:
        query = query.filter(
            LogSchema.status == log_filter.status.value,
        )
            
    if log_filter.facility:
        query = query.filter(
            LogSchema.facility == log_filter.facility,
        )

    if log_filter.event_name:
        query = query.filter(
            LogSchema.event_name == log_filter.event_name,
        )

    # Apply pagination
    offset = (log_filter.page - 1) * log_filter.limit
    query = query.offset(offset).limit(log_filter.limit)

    return query.all()