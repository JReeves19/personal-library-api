# Personal Library API

A REST API for managing a personal library using FastAPI and SQLite, with a Typer client for command-line interaction.

## Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Run the API: `uvicorn main:app --reload`
3. Access API docs: `http://127.0.0.1:8000/docs`
4. Run Typer client: `python client.py [command]`
5. Back up database: `python backup_gcs.py` or `python backup_s3.py`

## Endpoints
- POST `/books/`: Create a book
- GET `/books/`: List all books
- PUT `/books/{id}`: Get a specific book
- DELETE `/books/{id}`: Delete a book

## Typer Commands
- `python client.py create-book --title "Book Title" --author "Author Name" --year 2020`
- `python client.py get-books`
- `python client.py get-book --book-id 1`
- `python client.py update-book --book-id 1 --title "New Title" --author "New Author" --year 2021`
- `python client.py delete-book --book-id 1`
# personal-library-api