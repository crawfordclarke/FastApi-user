import asyncio
import uuid
import httpx
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import UserModel, UserResponse, UserCreate
from app.auth.hashing import hash_password



router = APIRouter(prefix="/api/V1/users", tags=["users"])


@router.get("/github/all")
async def get_all_github_profiles(db: Session = Depends(get_db)):
    users = db.query(UserModel).all()
    async with httpx.AsyncClient() as client:
        response = await asyncio.gather(
            *[client.get(f"https://api.github.com/users/{user.first_name}") for user in users])
        return [r.json() for r in response]

@router.get("/{user_id}/github")
async def get_github_profile(user_id : str, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    async with httpx.AsyncClient() as client:
        response = await client.get(f"https://api.github.com/users/{user.first_name}")
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"No github user found for {user.first_name}")
        return response.json()

@router.get("", response_model=List[UserResponse])
async def fetch_user(db : Session = Depends(get_db)):
    return db.query(UserModel).all()

@router.post("", response_model=UserResponse)
async def register_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = UserModel(
        first_name=user.first_name,
        last_name=user.last_name,
        password=hash_password(user.password),
        gender=user.gender,
        roles=",".join([r.value for r in user.roles])
        )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.delete("/{user_id}")
async def delete_user(user_id: str, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"No user found for {user_id}")
    db.delete(user)
    db.commit()
    return {"message": "User deleted"}

@router.put("/{user_id}", response_model=UserResponse)
async def update_user(replacement: UserCreate, user_id: str, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"No user found for {user_id}")
    if replacement.first_name is not None:
        user.first_name = replacement.first_name
    if replacement.last_name is not None:
        user.last_name = replacement.last_name
    if replacement.middle_name is not None:
        user.middle_name = replacement.middle_name
    if replacement.roles is not None:
        user.roles = ",".join([r.value for r in replacement.roles])
    db.commit()
    db.refresh(user)
    return user

