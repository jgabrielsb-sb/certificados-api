## Alembic Environment ##

This project uses ```Alembic``` to implement the database evolution and migrations.

### 1. Setting Alembic Environment ###

After running

```
alembic init alembic
```

A folder ```alembic``` will be created on the root.

To autogenerate the alembic migrations the file ```alembic/env.py``` has been edited by changing the target_metadata value:

```python
from certificados_app.db.schemas import Base
target_metadata = Base.metadata
```

The file ```alembic/env.py``` has been edited to enable autogeneration that comes from the models defined on ```src/certificados_app/db/schemas/schemas.py``` and to create the database on the url that is defined on the settings.

### 2. Workflow for changing database ####

To autogenerate a new migration, run:

```
alembic revision --autogenerate -m "commit message"
```

To upgrade the database with a new migration, you can:

```
alembic revision -m "commit message" # to add a new migration
alembic upgrade head # to update the database with the new migration
```

To downgrade the database

```
alembic downgrade base # to downgrade to base migration
alembic downgrade -1 # to downgrade by -1 migration
```


