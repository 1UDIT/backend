from fastapi import APIRouter
from pydantic import BaseModel
from app.utils.db import get_db

router = APIRouter()

class UserCreate(BaseModel):
    userName: str
    password: str
    role: str

@router.post("/")
async def create_user(user: UserCreate):
    db = get_db()

    # Check if username already exists
    existing_user = await db.users.find_one({"userName": user.userName})

    if existing_user:
        return {"message": "Username already exists"}

    # Insert new user
    await db.users.insert_one(user.model_dump())

    return {"message": "User created successfully"}