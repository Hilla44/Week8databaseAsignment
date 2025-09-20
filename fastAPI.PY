from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship, Session

DATABASE_URL = "mysql+pymysql://root:Mysql7644.@localhost/hillCidLB"  # Place YOUR username/password

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

# Database models
class Book(Base):
    __tablename__ = "BOOKTABLE"

    BookID = Column(Integer, primary_key=True, index=True)
    Book_Title = Column(String(255), unique=True, nullable=False)
    Writer = Column(String(100), nullable=False)

    lenders = relationship("Lender", back_populates="book", cascade="all, delete-orphan")

class Lender(Base):
    __tablename__ = "LENDERS_Table"

    Lender_ID = Column(Integer, primary_key=True, index=True)
    First_name = Column(String(100), nullable=False)
    Second_name = Column(String(100), nullable=False)
    Book_title = Column(String(255), nullable=False)
    BookID = Column(Integer, ForeignKey("BOOKTABLE.BookID"), nullable=False)

    book = relationship("Book", back_populates="lenders")

# Pydantic schemas
class BookBase(BaseModel):
    Book_Title: str
    Writer: str

class BookCreate(BookBase):
    BookID: int

class BookUpdate(BaseModel):
    Book_Title: Optional[str] = None
    Writer: Optional[str] = None

class BookOut(BookBase):
    BookID: int
    class Config:
        orm_mode = True

class LenderBase(BaseModel):
    First_name: str
    Second_name: str
    Book_title: str
    BookID: int

class LenderCreate(LenderBase):
    Lender_ID: int

class LenderUpdate(BaseModel):
    First_name: Optional[str] = None
    Second_name: Optional[str] = None
    Book_title: Optional[str] = None
    BookID: Optional[int] = None

class LenderOut(LenderBase):
    Lender_ID: int
    class Config:
        orm_mode = True

# FastAPI app
app = FastAPI(title="hillCidLB Book Lending API")

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Create tables (run once)
Base.metadata.create_all(bind=engine)

# CRUD for Books

@app.post("/books/", response_model=BookOut)
def create_book(book: BookCreate, db: Session = Depends(get_db)):
    db_book = db.query(Book).filter(Book.BookID == book.BookID).first()
    if db_book:
        raise HTTPException(status_code=400, detail="BookID already exists")
    db_book = Book(BookID=book.BookID, Book_Title=book.Book_Title, Writer=book.Writer)
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

@app.get("/books/", response_model=List[BookOut])
def read_books(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    books = db.query(Book).offset(skip).limit(limit).all()
    return books

@app.get("/books/{book_id}", response_model=BookOut)
def read_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.BookID == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.put("/books/{book_id}", response_model=BookOut)
def update_book(book_id: int, book_update: BookUpdate, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.BookID == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    if book_update.Book_Title:
        book.Book_Title = book_update.Book_Title
    if book_update.Writer:
        book.Writer = book_update.Writer
    db.commit()
    db.refresh(book)
    return book

@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.BookID == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    db.delete(book)
    db.commit()
    return {"message": f"Book {book_id} deleted."}

# CRUD for Lenders

@app.post("/lenders/", response_model=LenderOut)
def create_lender(lender: LenderCreate, db: Session = Depends(get_db)):
    db_lender = db.query(Lender).filter(Lender.Lender_ID == lender.Lender_ID).first()
    if db_lender:
        raise HTTPException(status_code=400, detail="Lender_ID already exists")

    # Check if the referenced book exists
    book = db.query(Book).filter(Book.BookID == lender.BookID).first()
    if not book:
        raise HTTPException(status_code=404, detail="Referenced BookID does not exist")

    # Enforce that lender can borrow one book at a time: check if lender already exists
    # (Assuming unique Lender_ID means a single lending)
    lender_db = Lender(
        Lender_ID=lender.Lender_ID,
        First_name=lender.First_name,
        Second_name=lender.Second_name,
        Book_title=lender.Book_title,
        BookID=lender.BookID
    )
    db.add(lender_db)
    db.commit()
    db.refresh(lender_db)
    return lender_db

@app.get("/lenders/", response_model=List[LenderOut])
def read_lenders(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    lenders = db.query(Lender).offset(skip).limit(limit).all()
    return lenders

@app.get("/lenders/{lender_id}", response_model=LenderOut)
def read_lender(lender_id: int, db: Session = Depends(get_db)):
    lender = db.query(Lender).filter(Lender.Lender_ID == lender_id).first()
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    return lender

@app.put("/lenders/{lender_id}", response_model=LenderOut)
def update_lender(lender_id: int, lender_update: LenderUpdate, db: Session = Depends(get_db)):
    lender = db.query(Lender).filter(Lender.Lender_ID == lender_id).first()
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    if lender_update.First_name:
        lender.First_name = lender_update.First_name
    if lender_update.Second_name:
        lender.Second_name = lender_update.Second_name
    if lender_update.Book_title:
        lender.Book_title = lender_update.Book_title
    if lender_update.BookID:
        # Validate referenced book exists
        book = db.query(Book).filter(Book.BookID == lender_update.BookID).first()
        if not book:
            raise HTTPException(status_code=404, detail="Referenced BookID does not exist")
        lender.BookID = lender_update.BookID
    db.commit()
    db.refresh(lender)
    return lender

@app.delete("/lenders/{lender_id}")
def delete_lender(lender_id: int, db: Session = Depends(get_db)):
    lender = db.query(Lender).filter(Lender.Lender_ID == lender_id).first()
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    db.delete(lender)
    db.commit()
    return {"message": f"Lender {lender_id} deleted."}
