# General Structure #

This project has the following structure:

```
-- alembic
-- docs
-- src
    -- api
    -- core
        -- models
        -- config.py
    -- db
-- tests
```

## SRC Directory ##

The folder that contains the source code for this project.

### API Package ###

The API package is separated by version. By separating the API in versions we define new ways to display data while maintaining old distributions to assure compatibility on the applications that uses this API.

Each version has it's own controllers, services and repos and are displayed on the following manner:

```
v1
    -- controllers
    -- services
    -- repos
    -- models
```

To know more about this architecture check the ```API documentation section```.

### Core Package ###

Core holds the domain logic of the project. It defines the core models of the project The structure:

```
core
    -- models # core models
    --config.py # general configuration
```

### DB package ###

DB package holds the database configuration files and models.














