from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from datetime import datetime

import json

from certificados_app.core.config import settings
from certificados_app.api.v1 import v1_router

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from certificados_app.api.v1.models import dto_responses
from certificados_app.api.v1.services.exceptions import *


def create_app() -> FastAPI:
    app = FastAPI(
        title="Certificados API",
        version=settings.API_VERSION,
        docs_url=f"{settings.API_PREFIX}/docs",
        redoc_url=f"{settings.API_PREFIX}/redoc",
        openapi_url=f"{settings.API_PREFIX}/openapi.json",
    )
    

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