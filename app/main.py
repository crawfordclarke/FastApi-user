import asyncio
import uuid
from contextlib import asynccontextmanager
from typing import List

import httpx
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session

from database import engine, get_db, SessionLocal
from models import Base, UserModel, UserResponse, UserCreate, Gender, Role


@asynccontextmanager
async def lifespan(app: FastAPI):
    # runs on startup
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(UserModel).count() == 0:
            db.add_all([
                UserModel(
                    id=uuid.uuid4().bytes,
                    first_name="Jamila",
                    last_name="Ahmed",
                    gender=Gender.female,
                    roles="student"
                ),
                UserModel(
                    id=uuid.uuid4().bytes,
                    first_name="Alex",
                    last_name="Ahmed",
                    gender=Gender.male,
                    roles="admin,user"
                )
            ])
            db.commit()
            print("✅ Database seeded")
    finally:
        db.close()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def root():
    return {"message": "Hello World"}

