from __future__ import annotations

from fastapi import APIRouter, Depends

from app.auth import AuthUser, get_optional_user
from app.config import settings

router = APIRouter(tags=["auth"])


@router.get("/me")
def me(user: AuthUser | None = Depends(get_optional_user)) -> dict:
    """Return the current user, or an anonymous marker.

    Shape is stable whether or not auth is configured so the web app can render
    a consistent header without special-casing the "no Supabase" deployment.
    """
    return {
        "authenticated": user is not None,
        "auth_enabled": settings.auth_enabled,
        "user": user.model_dump() if user else None,
    }
