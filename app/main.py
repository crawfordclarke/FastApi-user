
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.database import engine, get_db, SessionLocal
from app.models import Base, UserModel, UserResponse, UserCreate, Gender, Role
from app.routers import users, auth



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
app.include_router(users.router)
app.include_router(auth.router)

@app.get("/")
async def root():
    return {"message": "Hello World"}

