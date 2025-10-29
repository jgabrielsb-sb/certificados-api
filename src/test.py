from certificados_app.api.v1.models import dto_logs
from certificados_app.core.enum import Level, Status
from datetime import datetime

from certificados_app.api.v1.repos import logs_repo
from certificados_app.api.v1.services import logs_service

from certificados_app.db.session import session_maker
if __name__ == "__main__":
    log_create = dto_logs.LogCreate(
        timestamp=datetime.now(),
        facility="test_facility",
        event_name="test_event",
        level=Level.INFO,
        message="Test log message",
        status=Status.SUCCESS,
    )

    log_filter = dto_logs.LogFilter()
    with session_maker() as db_session:
        response = logs_service.get_logs(log_filter, db_session)
        print(response)
