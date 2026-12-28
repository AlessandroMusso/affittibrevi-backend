import jwt
from fastapi import Depends, HTTPException, Header
from app.config import settings


async def get_current_user(authorization: str | None = Header(None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Token mancante")

    token = authorization.split(" ", 1)[1]
    try:
        payload = jwt.decode(
            token,
            settings.SUPABASE_JWT_SECRET,
            algorithms=["HS256"],
            audience=settings.SUPABASE_JWT_AUDIENCE,
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Token scaduto")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Token non valido")


def require_role(*allowed_roles: str):
    async def _check(user: dict = Depends(get_current_user)) -> dict:
        app_metadata = user.get("app_metadata", {})
        role = app_metadata.get("role", "authenticated")
        if role not in allowed_roles:
            raise HTTPException(403, f"Ruolo '{role}' non autorizzato")
        return user
    return _check
