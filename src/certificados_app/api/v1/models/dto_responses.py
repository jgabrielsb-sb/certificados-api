from pydantic import (
    BaseModel, 
    Field
)

from typing import (
    List, 
    TypeVar, 
    Generic,
    Optional
)


T = TypeVar('T')

class PageMeta(BaseModel):
    page: int
    per_page: int
    total_items: int
    total_pages: int
    has_next: bool
    has_previous: bool

    model_config = {
        "json_schema_extra": {
            "example": {
                "page": 1,
                "per_page": 5,
                "total_items": 10,
                "total_pages": 2,
                "has_next": True,
                "has_previous": False
            }
        }
    }


class PaginatedResponse(BaseModel, Generic[T]):
    data: List[T]
    meta: PageMeta

class ErrorResponse(BaseModel):
    status_code: int 
    error: str
    message: str 
    path: Optional[str]
    timestamp: Optional[str] 

    model_config = {
        "json_schema_extra": {
            "example": {
                "status_code": 404,
                "error": "Not Found",
                "message": "Log with id 42 not found",
                "path": "/api/v1/logs/42",
                "timestamp": "2025-10-28T16:02:00Z"
            }
        }
    }


