import uvicorn
from certificados_app.api.main import create_app

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from certificados_app.api.v1.models import dto_responses
from datetime import datetime



def main() -> None:
    """
    The main function of the application.
    """
    app = create_app()

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        error_details = exc.errors()
        return JSONResponse(
            status_code=422,
            content=dto_responses.Error422Response(
                message="Invalid request body or parameters",
                path=request.url.path,
                timestamp=datetime.now().isoformat(),
            ).model_dump(mode="json"),
        )
    uvicorn.run(app, host="0.0.0.0", port=8000)

if __name__ == "__main__":
    main()