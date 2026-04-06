import uuid

from fastapi.security import OAuth2PasswordBearer, oauth2
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.sql import crud
from starlette import status

from app.auth.tokens import decode_token
from app.database import get_db
from app.models import UserModel

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    payload = decode_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user_id = payload.get("sub")
    user = db.query(UserModel).filter(UserModel.id == uuid.UUID(user_id).bytes).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user