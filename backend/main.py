from fastapi import FastAPI

from backend.app.api import notes
from backend.app.database import Base, engine

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Day4 Notes API", version="1.0.0")

app.include_router(notes.router, prefix="/notes", tags=["notes"])
