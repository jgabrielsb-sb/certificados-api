import uvicorn
from certificados_app.api.main import create_app

def main() -> None:
    """
    The main function of the application.
    """
    app = create_app()
    uvicorn.run(app, host="0.0.0.0", port=8000)

if __name__ == "__main__":
    main()