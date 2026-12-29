import json
import httpx
import jwt
from functools import lru_cache
from fastapi import Depends, HTTPException, Header
from app.config import settings


@lru_cache(maxsize=1)
def _get_jwks() -> list[dict]:
    """Scarica le chiavi pubbliche JWKS da Supabase."""
    url = f"{settings.SUPABASE_URL}/auth/v1/.well-known/jwks.json"
    response = httpx.get(url, timeout=10)
    response.raise_for_status()
    return response.json()["keys"]


def _get_public_key(kid: str | None):
    """Restituisce la chiave pubblica corrispondente al kid del token."""
    keys = _get_jwks()
    if kid:
        matched = [k for k in keys if k.get("kid") == kid]
        key_data = matched[0] if matched else keys[0]
    else:
        key_data = keys[0]
    return jwt.algorithms.ECAlgorithm.from_jwk(json.dumps(key_data))


async def get_current_user(authorization: str | None = Header(None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Token mancante")

    token = authorization.split(" ", 1)[1]
    try:
        header = jwt.get_unverified_header(token)
        alg = header.get("alg", "ES256")
        kid = header.get("kid")

        if alg == "HS256":
            # Fallback per token firmati con il vecchio sistema
            payload = jwt.decode(
                token,
                settings.SUPABASE_JWT_SECRET,
                algorithms=["HS256"],
                audience="authenticated",
            )
        else:
            # ES256 (ECC P-256) — verifica con JWKS
            public_key = _get_public_key(kid)
            payload = jwt.decode(
                token,
                public_key,
                algorithms=["ES256"],
                audience="authenticated",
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
