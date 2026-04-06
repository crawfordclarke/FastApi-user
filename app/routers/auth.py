from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from starlette import status
import uuid
from app.database import get_db
from app.models import UserModel, RefreshToken
from app.auth.hashing import verify_password
from app.auth.tokens import (
    create_access_token,
    create_refresh_token,
    decode_token,
    REFRESH_TOKEN_EXPIRE_DAYS
)

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    first_name: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


@router.post("/login", response_model=TokenResponse)
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(UserModel.
                   first_name == credentials.
                   first_name).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not verify_password(credentials.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    user_id = str(uuid.UUID(bytes=user.id))
    role = user.roles.split(",")[0]

    access_token = create_access_token(user_id, role)
    refresh_token = create_refresh_token(user_id)

    db.add(RefreshToken(
        token=refresh_token,
        user_id=user_id,
        expires_at=datetime.now(tz=timezone.utc) + timedelta(hours=24)
    ))
    db.commit()
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)