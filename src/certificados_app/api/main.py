from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware

from datetime import datetime, timezone

import json
import uuid

from certificados_app.core.config import settings
from certificados_app.api.v1 import v1_router

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from certificados_app.api.v1.models import dto_responses
from certificados_app.api.v1.services.exceptions import *
from certificados_app.api.v1.controllers.events import *

from certificados_app.core.observability.sinks import PsycopgEventSink
from certificados_app.core.observability.service import LogService

log_service = LogService(sinks=[
        PsycopgEventSink(
            dsn=settings.DB_URL,
            table_name="logs",
        )
    ]
)

def _client_ip(req: Request) -> str | None:
    return req.client.host if req.client else None

def create_app() -> FastAPI:
    app = FastAPI(
        title="Certificados API",
        version=settings.API_VERSION,
        docs_url=f"{settings.API_PREFIX}/docs",
        redoc_url=f"{settings.API_PREFIX}/redoc",
        openapi_url=f"{settings.API_PREFIX}/openapi.json",
    )
    
    @app.middleware("http")
    async def log_request_middleware(request: Request, call_next):
        request_id = str(uuid.uuid4())
        method = request.method
        route = request.url.path
        query_params = request.query_params
        body_bytes = await request.body()
        client_ip = _client_ip(request)

        try:
            response = await call_next(request)
            
            response_body = b""
            async for chunk in response.body_iterator:
                response_body += chunk
            status_code = response.status_code

            # Create a new Response to replace the StreamingResponse
            response = Response(
                content=response_body,
                status_code=response.status_code,
                headers=dict(response.headers),
                media_type=response.media_type,
            )

            # 2) request processed (success or not)
            log_service.register(
                HTTPRequestProcessedEvent(
                    request_id=request_id,
                    timestamp=datetime.now(timezone.utc),
                    http_method=method,
                    route=route,
                    client_ip=client_ip,
                    query_params=query_params,
                    status_code=status_code,
                    result=response_body.decode("utf-8"),
                    body=body_bytes.decode("utf-8") if body_bytes else None,
                    status=Status.SUCCESS if status_code >= 200 and status_code < 300 else Status.FAILURE,
                    level=Level.INFO,
                )
            )

            return response

        except Exception as e:
            # 3) error path
            log_service.register(
                HTTPRequestErrorEvent(
                    request_id=request_id,
                    timestamp=datetime.now(timezone.utc),
                    http_method=method,
                    route=route,
                    client_ip=client_ip,
                    status_code=500,
                    error_type=type(e).__name__,
                    error_message=str(e)[:300],
                    query_params=query_params,
                    body=body_bytes.decode("utf-8") if body_bytes else None,
                    result=None,
                )
            )
            raise

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content=dto_responses.Error422Response(
                message="Invalid request body or parameters",
                path=request.url.path,
                timestamp=datetime.now().isoformat(),
                details=json.dumps(exc.errors()),
            ).model_dump(mode="json"),
        )

    @app.exception_handler(NotFoundException)
    async def not_found_exception_handler(request: Request, exc: NotFoundException):
        return JSONResponse(
            status_code=404,
            content=dto_responses.Error404Response(
                message=str(exc),
                path=str(request.url),
                timestamp=datetime.now().isoformat(),
            ).model_dump(mode='json')
        )

    @app.exception_handler(ConflictException)
    async def conflict_exception_handler(request: Request, exc: ConflictException):
        return JSONResponse(
            status_code=409,
            content=dto_responses.Error409Response(
                message=str(exc),
                path=str(request.url),
                timestamp=datetime.now().isoformat(),
            ).model_dump(mode='json')
        )

    @app.exception_handler(InvalidFileException)
    async def invalid_file_exception_handler(request: Request, exc: InvalidFileException):
        return JSONResponse(
            status_code=400,
            content=dto_responses.Error400Response(
                message=str(exc),
                path=str(request.url),
                timestamp=datetime.now().isoformat(),
            ).model_dump(mode='json')
        )

    # Configure OpenAPI tags for documentation organization
    # Tags use "version/resource" format to create hierarchical sections
    app.openapi_tags = [
        {
            "name": "v1/logs",
            "description": "Log management endpoints (API v1)",
        },
        {
            "name": "v1/document-types",
            "description": "Document type management endpoints (API v1)",
        },
        {
            "name": "v1/documents",
            "description": "Document management endpoints (API v1)",
        },
        {
            "name": "v1/suppliers",
            "description": "Supplier management endpoints (API v1)",
        },
    ]

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include versioned routers
    app.include_router(v1_router)
    return app