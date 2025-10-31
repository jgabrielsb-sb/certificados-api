from fastapi import APIRouter

from certificados_app.core.config import settings

from .controllers.logs_controller import router as logs_router
from .controllers.supplier_controller import router as supplier_router
from .controllers.document_controller import router as document_router
from .controllers.document_type_controller import router as document_type_router

v1_router = APIRouter(prefix=f"{settings.API_PREFIX}/v1")

# Include routers with compound tags: version/resource format
# This creates sections: "v1/logs", "v1/certificados" in Swagger
v1_router.include_router(logs_router)
v1_router.include_router(supplier_router)
v1_router.include_router(document_router)
v1_router.include_router(document_type_router)
