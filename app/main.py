from fastapi import FastAPI
from .database import SessionLocal, engine, Base


app = FastAPI(title="Furniture Store API")


Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Импортируем routes после определения app и get_db
from . import routes


