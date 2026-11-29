import typer
import requests
import json

app = typer.Typer()
API_URL = "http://127.0.0.1:8000"

@app.command()
def create_book(title: str, author: str, year: int):
    """Create a new book in the library."""
    response = requests.post(f"{API_URL}/books/", json={"title": title, "author": author, "year": year})
    typer.echo(json.dumps(response.json(), indent=2))

@app.command()
def get_books(skip: int = typer.Option(0, help="Number of books to skip"),
              limit: int = typer.Option(2, help="Maximum number of books to return")):
    """Retrieve all books in the library."""
    response = requests.get(f"{API_URL}/books/", params={"skip": skip, "limit": limit})
    typer.echo(json.dumps(response.json(), indent=2))

@app.command()
def get_books_by_author(author: str):
    """Get books in the library by author."""
    response = requests.get(f"{API_URL}/books/author/{author}")
    typer.echo(json.dumps(response.json(), indent=2))

@app.command()
def get_books_year_filter(start_date: int, end_date: int):
    """Get books in the library by year range."""
    response = requests.get(f"{API_URL}/books/year/{start_date}/{end_date}")
    typer.echo(json.dumps(response.json(), indent=2))

@app.command()
def get_book(book_id: int):
    """Retrieve a book by ID."""
    response = requests.get(f"{API_URL}/books/{book_id}")
    typer.echo(json.dumps(response.json(), indent=2))

@app.command()
def update_book(book_id: int,title: str, author: str, year: int):
    """Update a book by ID."""
    response = requests.put(f"{API_URL}/books/{book_id}", json={"title": title, "author": author, "year": year})
    typer.echo(json.dumps(response.json(), indent=2))

@app.command()
def delete_book(book_id: int):
    """Delete a book by ID."""
    response = requests.delete(f"{API_URL}/books/{book_id}")
    typer.echo(json.dumps(response.json(), indent=2))

if __name__ == "__main__":
    app()