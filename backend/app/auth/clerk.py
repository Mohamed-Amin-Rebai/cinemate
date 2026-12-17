from __future__ import annotations

from functools import lru_cache
from typing import Any

import jwt
from jwt import PyJWKClient
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from prisma.models import User

from app.config import get_settings
from app.services.user_service import ensure_user

# ---------------------------------------------------------------------------
# JWKS client (cached — PyJWKClient handles key caching internally)
# ---------------------------------------------------------------------------

@lru_cache(maxsize=4)
def _jwks_client(jwks_url: str) -> PyJWKClient:
    return PyJWKClient(jwks_url)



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
    settings = get_settings()
    clerk_issuer = settings.clerk_issuer
    clerk_jwt_key = settings.clerk_jwt_key

    if not clerk_issuer:
        raise RuntimeError("CLERK_ISSUER is not set in environment.")

    try:
        if clerk_jwt_key:
            signing_key = clerk_jwt_key
        else:
            jwks_url = f"{clerk_issuer}/.well-known/jwks.json"
            signing_key = _jwks_client(jwks_url).get_signing_key_from_jwt(token).key

        decode_kwargs: dict[str, Any] = {
            "algorithms": ["RS256"],
            "leeway": 10,
            "issuer": clerk_issuer,
            "options": {
                "verify_signature": True,
                "verify_exp": True,
                "verify_nbf": True,
                "verify_iat": True,
                "verify_iss": True,
                # Clerk does not always set `aud`, so don't require it.
                "verify_aud": False,
                "require": ["sub", "exp"],
            },
        }

        claims = jwt.decode(
            token,
            signing_key,
            **decode_kwargs,
        )

    except jwt.ExpiredSignatureError:
        raise _unauthorized("Token has expired.")
    except jwt.InvalidTokenError as e:
        raise _unauthorized(f"Invalid token: {e}")

    # Authorized party check: when configured, require a matching `azp` claim.
    authorized_parties = settings.clerk_authorized_parties
    if authorized_parties:
        azp = claims.get("azp")
        if not azp or azp not in authorized_parties:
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

    user = await ensure_user(
        clerk_id=clerk_id,
        email=email,
        username=username,
    )
    if not user:
        raise _unauthorized("User could not be provisioned or found.")
    return user