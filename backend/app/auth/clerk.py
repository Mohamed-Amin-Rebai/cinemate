from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

import jwt
from jwt import PyJWKClient
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from prisma.models import User

from app.services.user_service import ensure_user


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

CLERK_ISSUER = os.environ["CLERK_ISSUER"].rstrip("/")
CLERK_JWKS_URL = f"{CLERK_ISSUER}/.well-known/jwks.json"

# Optional: comma-separated list of allowed `azp` values (your frontend origins)
# If unset, we skip the azp check.
_azp_env = os.environ.get("CLERK_AUTHORIZED_PARTIES", "")
CLERK_AUTHORIZED_PARTIES = {
    origin.strip() for origin in _azp_env.split(",") if origin.strip()
}


# ---------------------------------------------------------------------------
# JWKS client (cached — PyJWKClient handles key caching internally)
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def _jwks_client() -> PyJWKClient:
    return PyJWKClient(CLERK_JWKS_URL)


# ---------------------------------------------------------------------------
# Bearer extractor
# ---------------------------------------------------------------------------

_bearer = HTTPBearer(auto_error=False)


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


# ---------------------------------------------------------------------------
# Token verification
# ---------------------------------------------------------------------------

def _verify_token(token: str) -> dict[str, Any]:
    """
    Verify a Clerk session JWT and return its claims.

    Raises HTTPException(401) if the token is invalid.
    """
    try:
        signing_key = _jwks_client().get_signing_key_from_jwt(token).key

        claims = jwt.decode(
            token,
            signing_key,
            algorithms=["RS256"],
            issuer=CLERK_ISSUER,
            options={
                "verify_signature": True,
                "verify_exp": True,
                "verify_iss": True,
                # Clerk does not always set `aud`, so don't require it.
                "verify_aud": False,
                "require": ["sub", "exp", "iss"],
            },
        )
    except jwt.ExpiredSignatureError:
        raise _unauthorized("Token has expired.")
    except jwt.InvalidTokenError as e:
        raise _unauthorized(f"Invalid token: {e}")

    # Optional azp check (recommended for browser apps)
    if CLERK_AUTHORIZED_PARTIES:
        azp = claims.get("azp")
        if azp and azp not in CLERK_AUTHORIZED_PARTIES:
            raise _unauthorized("Token issued to an unauthorized party.")

    return claims


# ---------------------------------------------------------------------------
# FastAPI dependency
# ---------------------------------------------------------------------------

async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> User:
    """
    FastAPI dependency: verify the Clerk JWT and return the MongoDB User.
    Creates the user on first sight if they don't exist yet.
    """
    if credentials is None or not credentials.credentials:
        raise _unauthorized("Missing bearer token.")

    claims = _verify_token(credentials.credentials)

    clerk_id: str = claims["sub"]
    email: str | None = claims.get("email")
    username: str | None = claims.get("username")

    return await ensure_user(
        clerk_id=clerk_id,
        email=email,
        username=username,
    )