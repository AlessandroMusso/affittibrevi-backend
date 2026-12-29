from supabase import create_client
from fastapi import Depends, HTTPException, Header
from app.config import settings

supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)

async def get_current_user(authorization: str | None = Header(None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Token mancante")
    token = authorization.split(" ", 1)[1]
    try:
        user = supabase.auth.get_user(token)
        if not user or not user.user:
            raise HTTPException(401, "Token non valido")
        return {
            "sub": user.user.id,
            "email": user.user.email,
            "app_metadata": user.user.app_metadata or {},
        }
    except Exception:
        raise HTTPException(401, "Token non valido")

def require_role(*allowed_roles: str):
    async def _check(user: dict = Depends(get_current_user)) -> dict:
        role = user.get("app_metadata", {}).get("role", "authenticated")
        if role not in allowed_roles:
            raise HTTPException(403, f"Ruolo '{role}' non autorizzato")
        return user
    return _check
