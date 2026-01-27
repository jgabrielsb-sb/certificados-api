from typing import List, Tuple
from datetime import datetime, timezone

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
        session: The database session
    """
    now = datetime.now(timezone.utc)
    db_log = LogSchema(
        **log.model_dump(),
        created_at=now,
        updated_at=now
    )
    session.add(db_log)
    session.flush()
    return db_log

def get(
    log_filter: dto_logs.LogFilter,
    session: Session
) -> Tuple[List[dto_logs.LogResponse], int]:
    """
    Get all logs based on the filter
    Arguments:
        log_filter: The filter to apply to the logs
        session: Database session
    Returns:
        A list of logs and the total number of items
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
    total_items = query.count()
    offset = (log_filter.page - 1) * log_filter.limit
    query = query.offset(offset).limit(log_filter.limit)
    return query.all(), total_items

def get_by_id(
    log_id: int,
    session: Session
) -> dto_logs.LogResponse:
    """
    Get a log by id
    Arguments:
        log_id: The id of the log to get
        session: The database session
    Returns:
        The log if found, None otherwise
    """
    return session.query(
        LogSchema
    ).filter(LogSchema.id == log_id).first()