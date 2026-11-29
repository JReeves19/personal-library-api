from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()
engine = create_engine('sqlite:///library.db')

class Book(Base):
    __tablename__ = 'books'
    id = Column(Integer, primary_key=True)
    title = Column(String)
    author = Column(String)
    year = Column(Integer)
    cover_url = Column(String, nullable=True)

Base.metadata.create_all(engine)

def get_db():
    db = sessionmaker(bind=engine)()
    try:
        yield db
    finally:
        db.close()