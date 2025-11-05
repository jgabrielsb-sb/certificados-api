from pydantic import BaseModel, model_validator, field_validator

from typing import Optional

from certificados_app.core.models import dto_logs
from certificados_app.core.enum import Level, Status

class ControllerEvent(dto_logs.BaseLog):
    facility: str = "api.controllers"

    http_method: str
    route: str
    client_ip: str
    query_params: dict[str, str]
    body: Optional[str] = None

    @model_validator(mode="after")
    def set_details(self) -> "ControllerEvent":
        self.details = {
            "http_method": self.http_method,
            "route": self.route,
            "client_ip": self.client_ip,
            "query_params": self.query_params,
            "body": self.body,
        }
        return self

    
class HTTPRequestReceivedEvent(ControllerEvent):
    event_name: str = "http_request_received"
    level: Level = Level.INFO
    status: Status = Status.SUCCESS
    message: str = "HTTP Request Received. See metadata to see request details."

class HTTPRequestProcessedEvent(ControllerEvent):
    event_name: str = "http_request_processed"
    message: str = "HTTP Request Processed. See metadata to see response details."
    
    status_code: int
    @model_validator(mode="after")
    def set_details(self) -> "HTTPRequestProcessedEvent":
        self.details = {
            "http_method": self.http_method,
            "route": self.route,
            "client_ip": self.client_ip,
            "status_code": self.status_code,
            "query_params": self.query_params,
            "body": self.body,
        }
        return self

class HTTPRequestErrorEvent(ControllerEvent):
    event_name: str = "http_request_error"
    level: Level = Level.ERROR
    status: Status = Status.FAILURE
    message: str = "HTTP Request Error. See metadata to see error details."

    status_code: int
    error_type: str
    error_message: str
    @model_validator(mode="after")
    def set_details(self) -> "HTTPRequestErrorEvent":
        self.details = {
            "http_method": self.http_method,
            "route": self.route,
            "client_ip": self.client_ip,
            "status_code": self.status_code,
            "error_type": self.error_type,
            "error_message": self.error_message,
            "query_params": self.query_params,
            "body": self.body,
        }
        return self
