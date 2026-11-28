from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import Book, get_db

app = FastAPI(title="Personal Library API", description="API for managing a personal library")

class BookModel(BaseModel):
    title: str
    author: str
    year: int

@app.post("/books/", response_model=BookModel)
def create_book(book:BookModel, db: Session = Depends(get_db())):
    db_book = Book(title=book.title, author=book.author, year=book.year)
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

@app.get("/books/")
def get_books(db: Session = Depends(get_db())):
    return db.query(Book).all()

@app.get("/books/{book_id}")
def get_book(book_id: int, db: Session = Depends(get_db())):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.put("/books/{book_id}", response_model=BookModel)
def update_book(book_id: int, book: BookModel, db: Session = Depends(get_db())):
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    db_book.title = book.title
    db_book.author = book.author
    db_book.year = book.year
    db.commit()
    return db_book

@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db())):
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    db.delete(db_book)
    db.commit()
    return {"message": "Book deleted"}