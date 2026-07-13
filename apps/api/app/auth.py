"""Supabase (GoTrue) JWT authentication.

Supabase issues HS256-signed access tokens for authenticated users. We verify
them with the project JWT secret (``SUPABASE_JWT_SECRET``). Auth is optional:
when no secret is configured, every request is treated as anonymous so the
public browsing + anonymous-run flows keep working with no credentials.
"""

from __future__ import annotations

import jwt
from fastapi import Depends, HTTPException, Request
from pydantic import BaseModel

from app.config import settings


class AuthUser(BaseModel):
    id: str
    email: str | None = None
    role: str | None = None


def _decode(token: str) -> dict:
    return jwt.decode(
        token,
        settings.supabase_jwt_secret,
        algorithms=["HS256"],
        audience=settings.supabase_jwt_audience,
    )


def _extract_bearer(request: Request) -> str | None:
    header = request.headers.get("authorization") or request.headers.get("Authorization")
    if not header:
        return None
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token:
        return None
    return token.strip()


def get_optional_user(request: Request) -> AuthUser | None:
    """Return the authenticated user, or None when unauthenticated/anonymous.

    Never raises for missing credentials — only for a present-but-invalid token,
    which is a genuine client error worth surfacing.
    """
    if not settings.auth_enabled:
        return None
    token = _extract_bearer(request)
    if not token:
        return None
    try:
        claims = _decode(token)
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=401, detail="invalid or expired token") from exc

    subject = claims.get("sub")
    if not subject:
        raise HTTPException(status_code=401, detail="token missing subject")
    return AuthUser(id=subject, email=claims.get("email"), role=claims.get("role"))


def require_user(user: AuthUser | None = Depends(get_optional_user)) -> AuthUser:
    """Dependency for endpoints that must have an authenticated user."""
    if user is None:
        detail = (
            "authentication required"
            if settings.auth_enabled
            else "authentication is not configured on this server"
        )
        raise HTTPException(status_code=401, detail=detail)
    return user
