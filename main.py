import os
import uuid
import boto3
from botocore.exceptions import ClientError

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from database import Book, get_db

app = FastAPI(title="Personal Library API", description="API for managing a personal library")

class BookModel(BaseModel):
    title: str
    author: str
    year: int = Field(...,ge=1800, le=2025)
    cover_url: str | None = None

@app.post("/books/", response_model=BookModel)
def create_book(book:BookModel, db: Session = Depends(get_db)):
    db_book = Book(title=book.title, author=book.author, year=book.year, cover_url=book.cover_url)
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

@app.get("/books/")
def get_books(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return db.query(Book).offset(skip).limit(limit).all()

@app.get("/books/author/{author}")
def get_books_by_author(author: str, db: Session = Depends(get_db)):
    books = db.query(Book).filter(Book.author.ilike(f"%{author}%")).all()
    if not books:
        raise HTTPException(status_code=404, detail="No books found for that author")
    return books

@app.get("/books/year/{start_date}/{end_date}")
def get_books_year_filter(start_date: int, end_date: int, db: Session = Depends(get_db)):
    books = db.query(Book).filter(Book.year.between(start_date,end_date)).all()
    if not books:
        raise HTTPException(status_code=404, detail="No books found for that year range")
    return books

@app.get("/books/{book_id}")
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.post("/books/{book_id}/cover")
def upload_book_cover(book_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Upload an image file")

    bucket_name = os.environ.get("S3_BUCKET_NAME")
    if not bucket_name:
        raise HTTPException(status_code=500, detail="S3_BUCKET_NAME environment variable is not set")

    original_filename = os.path.basename(file.filename or "cover")
    object_key = f"book-covers/{uuid.uuid4()}-{original_filename}"
    s3 = boto3.client("s3")
    try:
        s3.upload_fileobj(
            file.file,
            bucket_name,
            object_key,
            ExtraArgs={"ContentType": file.content_type}
        )
    except ClientError as exc:
        raise HTTPException(status_code=502, detail="Could not upload the cover to S3")

    book.cover_url = object_key
    db.commit()
    db.refresh(book)

    try:
        view_url = s3.generate_presigned_url(
            "get_object", 
            Params={"Bucket": bucket_name, "Key": object_key},
            ExpiresIn=3600
        )
    except ClientError as exc:
        raise HTTPException(status_code=502, detail="Cover uploaded, but a viewing link could not be created")

    return {
        "book_id": book.id,
        "cover_url": book.cover_url,
        "view_url": view_url,
        "url_expires_in_seconds": 3600
    }

@app.put("/books/{book_id}", response_model=BookModel)
def update_book(book_id: int, book: BookModel, db: Session = Depends(get_db)):
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    db_book.title = book.title
    db_book.author = book.author
    db_book.year = book.year
    db_book.cover_url = book.cover_url
    db.commit()
    return db_book

@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    db.delete(db_book)
    db.commit()
    return {"message": "Book deleted"}

