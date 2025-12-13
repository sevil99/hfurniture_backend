from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from .database import SessionLocal
from .models import Furniture

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def root():
    return {"status": "Furniture store API is running"}

@app.get("/furniture")
def get_furniture(db: Session = Depends(get_db)):
    return db.query(Furniture).all()
