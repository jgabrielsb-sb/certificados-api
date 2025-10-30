from pydantic import BaseModel, Field

from certificados_app.core.models.dto_logs import BaseLog

from certificados_app.core.enum import (
    Level,
    Status,
)

from typing import Optional

from datetime import datetime

class LogFilter(BaseModel):
    """
    Filter model for querying logs.
    All parameters are optional and can be used as query parameters in GET requests.
    """
    start_date: Optional[datetime] = Field(
        None,
        description="Start date for filtering logs. Use ISO 8601 format (e.g., '2025-10-29T15:09:09.076Z' or '2025-10-29T15:09:09'). Only logs with timestamp >= start_date will be returned.",
        examples=["2025-10-29T15:09:09.076Z", "2025-10-29T15:09:09"]
    )
    end_date: Optional[datetime] = Field(
        None,
        description="End date for filtering logs. Use ISO 8601 format (e.g., '2025-10-29T15:09:09.076Z' or '2025-10-29T15:09:09'). Only logs with timestamp <= end_date will be returned.",
        examples=["2025-10-29T15:09:09.076Z", "2025-10-29T15:09:09"]
    )

    facility: Optional[str] = Field(
        None,
        description="Filter logs by facility name (exact match)",
        examples=["auth_service", "payment_service"]
    )
    event_name: Optional[str] = Field(
        None,
        description="Filter logs by event name (exact match)",
        examples=["user_login", "payment_processed"]
    )

    level: Optional[Level] = Field(
        None,
        description="Filter logs by level. Valid values: DEBUG, INFO, WARNING, ERROR, CRITICAL",
        examples=[Level.INFO, Level.ERROR]
    )
    
    status: Optional[Status] = Field(
        None,
        description="Filter logs by status. Valid values: SUCCESS, FAILURE",
        examples=[Status.SUCCESS, Status.FAILURE]
    )

    page: Optional[int] = Field(
        1,
        ge=1,
        description="Page number for pagination (starts at 1)",
        examples=[1, 2, 3]
    )

    limit: Optional[int] = Field(
        10,
        ge=1,
        le=100,
        description="Number of items per page (max 100)",
        examples=[10, 20, 50]
    )

class LogCreate(BaseLog):
    """
    The model for creating a log.
    """
    pass
    

class LogResponse(BaseLog):
    id: int


