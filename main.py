from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel, ConfigDict
from typing import List, Optional

# --- Configuration & Database Setup ---
SQLALCHEMY_DATABASE_URL = "sqlite:///./items.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- SQLAlchemy Models ---
class ItemModel(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, index=True, nullable=True)

# Create tables
Base.metadata.create_all(bind=engine)

# --- Pydantic Schemas ---
class ItemBase(BaseModel):
    name: str
    description: Optional[str] = None

class ItemCreate(ItemBase):
    pass

class ItemResponse(ItemBase):
    id: int
    model_config = ConfigDict(from_attributes=True) # Enables ORM mode for Pydantic V2

# --- FastAPI App ---
app = FastAPI(title="Latihan FastAPI - Items", version="1.0.0")

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Endpoints ---

@app.on_event("startup")
def startup_event():
    # Insert dummy data if table is empty
    db = SessionLocal()
    if db.query(ItemModel).count() == 0:
        db.add(ItemModel(name="Laptop", description="Laptop Gaming"))
        db.add(ItemModel(name="Mouse", description="Mouse Wireless"))
        db.commit()
    db.close()

@app.get("/items/", response_model=List[ItemResponse], summary="Get All Items")
def get_items(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    """
    Mengambil semua data items dari database.
    Mendukung pagination melalui parameter `skip` dan `limit`.
    """
    items = db.query(ItemModel).offset(skip).limit(limit).all()
    return items

@app.get("/items/{id}", response_model=ItemResponse, summary="Get Item by ID")
def get_item(id: int, db: Session = Depends(get_db)):
    """
    Mengambil satu data item berdasarkan ID.
    Jika tidak ditemukan, akan mengembalikan error 404.
    """
    item = db.query(ItemModel).filter(ItemModel.id == id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
