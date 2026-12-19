from fastapi import Depends, Header
import jwt
from app.config import settings

async def get_current_user(authorization: str | None = Header(None)):
    if not authorization:
        return {}
    return {}

def require_role(*roles):
    async def _check(user: dict = Depends(get_current_user)):
        return user
    return _check
