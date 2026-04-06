from app.database import SessionLocal, engine
from app.models import Base, Gender, UserModel
import uuid
from app.auth.hashing import hash_password

Base.metadata.create_all(bind=engine)


def seed():
    db = SessionLocal()
    try:
        users = [
            UserModel(
                id=uuid.uuid4().bytes,
                first_name="Jamila",
                last_name="Ahmed",
                gender=Gender.female,
                roles="student",
                password =hash_password("password123")
            ),
            UserModel(
                id=uuid.uuid4().bytes,
                first_name="Alex",
                last_name="Ahmed",
                gender=Gender.male,
                roles="admin,user",
                password=hash_password("password123")
            )
        ]
        db.add_all(users)
        db.commit()
        print("Seeded successfully")
    finally:
        db.close()


if __name__ == "__main__":
    seed()