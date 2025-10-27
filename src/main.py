from certificados_app.db.session import create_db

def main() -> None:
    """
    The main function of the application.
    """
    create_db()

if __name__ == "__main__":
    main()