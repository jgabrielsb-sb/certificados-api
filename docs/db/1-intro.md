# Database Package #

The database package defines the configuration of the database and the models.

The migrations are managed using ```Alembic``` and the models of the database by ```SQLAlchemy```

### 1. Configuring ENV variables ###

To define the database you must first define the variables on ```.env``` file:

```
DB_USER=
DB_PASSWORD=
DB_HOST=
DB_PORT=
DB_NAME=
DB_DRIVER=
```

Then, the database url will be displayed as a setting variable as:
```
{self.DB_DRIVER}://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}
```

Check ```src/certificados_app/core/config.py``` to see how the settings variables are managed.

### 2. Initializing Database ###

The schemas of the database tables are defined on ```src/certificados_app/db/schemas/schemas.py```. 

To initialize the database containing the tables defined on the file above, you should run:

```
make db-create
```

























