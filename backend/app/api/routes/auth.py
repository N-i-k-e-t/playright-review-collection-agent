from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, status
from jose import jwt

from app.config.settings import settings

router = APIRouter()


@router.post("/login")
async def login(username: str, password: str) -> dict[str, str]:
    if username != "admin" or password != "admin":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    expires = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    token = jwt.encode({"sub": username, "exp": expires}, settings.secret_key, algorithm=settings.algorithm)
    return {"access_token": token, "token_type": "bearer"}


@router.post("/refresh")
async def refresh(token: str) -> dict[str, str]:
    return {"access_token": token, "token_type": "bearer"}
