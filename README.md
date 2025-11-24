### Introduction ###

This project is an implementation of an API to manage **Certidão** Documents. 
It uses:
    
    * FastAPI to manage the API routes;
    * SQLAlchemy to manage database connections and database models;
    * Alembic to manage database control version;

### How to run on development ###

Note: This project uses uv as the Python project manager.
Install it first using:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh

```

Install the dependencies:
```
uv sync
```


Define .env variables by checking the .env.sample:
```bash
cp .env.sample .env # create your .env by copying .env sample
```

Initialize the database by running:
```bash
uv run alembic upgrade head
```

If you want to, you can insert the default that by running:

```bash
uv run make db-insert-initial-data
```

To run locally, go to the project root and run:
```bash
uv run python src/run_api.py
```

To run the tests: 
```bash
uv run pytest
```

### How to run on production ###

To run on production, set the docker environement variable that are defined on .env.sample.

Then, run:

```bash
docker compose up --build
```





