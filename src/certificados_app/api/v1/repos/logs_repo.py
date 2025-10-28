from typing import List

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
    return db_log

# def get(
#     log_filter: dto_logs.LogFilter
# ) -> List[dto_logs.LogResponse]:
#     """
#     Get all logs based on the filter
#     Arguments:
#         log_filter: The filter to apply to the logs
#     Returns:
#         A list of logs
#     """
#     with context.session_maker() as session:
#         with session.begin():
#             query = session.query(LogSchema)

#             if log_filter.start_date:
#                 query = query.filter(
#                     LogSchema.timestamp >= log_filter.start_date,
#                 )

#             if log_filter.end_date:
#                 query = query.filter(
#                     LogSchema.timestamp <= log_filter.end_date,
#                 )

#             if log_filter.level:
#                 query = query.filter(
#                     LogSchema.level == log_filter.level.value,
#                 )

#             if log_filter.status:
#                 query = query.filter(
#                     LogSchema.status == log_filter.status.value,
#                 )
                
#             if log_filter.facility:
#                 query = query.filter(
#                     LogSchema.facility == log_filter.facility,
#                 )

#             if log_filter.event_name:
#                 query = query.filter(
#                     LogSchema.event_name == log_filter.event_name,
#                 )

#             return query.all()
        
        