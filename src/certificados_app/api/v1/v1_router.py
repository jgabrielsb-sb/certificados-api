from fastapi import APIRouter

from certificados_app.core.config import settings

from .controllers.logs_controller import router as logs_router
from .controllers.certificado_controller import router as certificado_router

v1_router = APIRouter(prefix=f"{settings.API_PREFIX}/v1")

# Include routers with compound tags: version/resource format
# This creates sections: "v1/logs", "v1/certificados" in Swagger
v1_router.include_router(logs_router)
v1_router.include_router(certificado_router)