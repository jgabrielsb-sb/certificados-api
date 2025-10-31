.PHONY: clean

clean:
	find . -type d -name "__pycache__" -exec rm -r {} +
	find . -type f -name "*.py[co]" -delete
	find . -type f -name "*~" -delete



###### DATABASE MANAGEMENT COMMANDS ######
db-create:
	uv run src/certificados_app/db/scripts/create_database.py

db-insert-initial-data:
	uv run src/certificados_app/db/scripts/insert_initial_data.py


	

