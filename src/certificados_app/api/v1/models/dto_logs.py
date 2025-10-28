from pydantic import BaseModel

from certificados_app.core.models.dto_logs import BaseLog

from certificados_app.core.enum import (
    Level,
    Status,
)

from typing import Optional

from datetime import datetime

class LogFilter(BaseModel):
    start_date: Optional[datetime] = None 
    end_date: Optional[datetime] = None

    facility: Optional[str] = None
    event_name: Optional[str] = None

    level: Optional[Level] = None
    status: Optional[Status] = None

    page: Optional[int] = 1
    limit: Optional[int] = 10

class LogCreate(BaseLog):
    """
    The model for creating a log.
    """
    pass
    

class LogResponse(BaseLog):
    id: int


