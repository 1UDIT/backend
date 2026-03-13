from fastapi import APIRouter, HTTPException, Request, Query
from pydantic import BaseModel
from app.utils.db import get_db
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

router = APIRouter() 




class LoginRequest(BaseModel):
    userName: str
    password: str

@router.post("/")
@limiter.limit("5/minute")
async def login(request: Request, data: LoginRequest): 
    db = get_db()

    user = await db.users.find_one(
        {"userName": data.userName}
    )

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user["password"] != data.password:
        raise HTTPException(status_code=401, detail="Invalid password")

    return {
        "userName": user["userName"],
        "role": user["role"],
    }

@router.get("/files")
async def get_files(username: str = Query(...), role: str = Query(...)):
    db = get_db()

    # Admin can see all files
    if role == "admin":
        files = await db.analytics.find(
            {},
            {"filename": 1, "uploaded_at": 1, "username": 1, "role":1}
        ).to_list(100)

    # Normal user sees only their files
    else:
        files = await db.analytics.find(
            {"username": username},
            {"filename": 1, "uploaded_at": 1, "role":1, "username": username}
        ).to_list(100)

    for f in files:
        f["_id"] = str(f["_id"])

    return files