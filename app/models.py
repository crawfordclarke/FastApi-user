import datetime
import uuid
from sqlalchemy.dialects.sqlite import BLOB
from app.database import Base
from enum import Enum
from sqlalchemy import Column, String, Enum as SAEnum, DateTime
from pydantic import BaseModel, model_validator
from typing import Optional, List
from datetime import datetime, timezone


class Gender(str, Enum):
    male  = "male"
    female = "female"

class Role(str, Enum):
    admin = "admin"
    user = "user"
    student = "student"

#SQLAlchemy

class UserModel(Base):
    __tablename__ = "users"

    id = Column(BLOB, primary_key=True, default=lambda: uuid.uuid4().bytes)
    first_name = Column(String, nullable=False)
    middle_name = Column(String, nullable=True)
    last_name = Column(String, nullable=False)
    gender = Column(SAEnum(Gender), nullable=False)
    roles = Column(String, nullable=False)
    password = Column(String, nullable=False)

class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    token = Column(String, primary_key=True)
    user_id = Column(String, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)

    @property
    def is_expired(self):
        return datetime.now(timezone.utc) > self.expires_at

#pydantic

class UserBase(BaseModel):
    first_name: str
    middle_name: Optional[str] = None
    last_name: str
    gender: Gender
    roles: List[Role]

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: str
    roles: List[Role]

    @model_validator(mode='before')
    @classmethod
    def coerce_fields(cls, data):
        # convert bytes id to string
        if hasattr(data, '__dict__'):
            data = data.__dict__
        if isinstance(data.get('id'), bytes):
            data['id'] = str(uuid.UUID(bytes=data['id']))
        # convert comma-separated roles string to list
        if isinstance(data.get('roles'), str):
            data['roles'] = data['roles'].split(',')
        return data

    class Config:
        from_attributes = True


