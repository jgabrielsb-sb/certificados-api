from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from certificados_app.core.config import settings
from certificados_app.api.v1 import v1_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Certificados API",
        version=settings.API_VERSION,
        docs_url=f"{settings.API_PREFIX}/docs",
        redoc_url=f"{settings.API_PREFIX}/redoc",
        openapi_url=f"{settings.API_PREFIX}/openapi.json",
    )
    
    # Configure OpenAPI tags for documentation organization
    # Tags use "version/resource" format to create hierarchical sections
    app.openapi_tags = [
        {
            "name": "v1/logs",
            "description": "Log management endpoints (API v1)",
        },
        {
            "name": "v1/certificados",
            "description": "Certificado management endpoints (API v1)",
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