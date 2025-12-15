from fastapi import FastAPI
from .database import engine, Base

app = FastAPI(title="Furniture Store API")

Base.metadata.create_all(bind=engine)

from . import routes


