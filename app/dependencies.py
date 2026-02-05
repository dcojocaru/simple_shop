from __future__ import annotations

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import auth
from app.services.payment import build_registry
from app.services.plugins import load_plugins

payment_registry = build_registry()
plugin_registry = load_plugins()


def get_payment_registry():
    return payment_registry


def get_plugin_registry():
    return plugin_registry


def _extract_token(request: Request) -> str | None:
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        return auth_header.split(" ", 1)[1]
    return request.cookies.get("session_token")


def get_optional_user(request: Request, db: Session = Depends(get_db)):
    token = _extract_token(request)
    if not token:
        return None
    return auth.get_user_for_token(db, token)


def get_current_user(
    request: Request, db: Session = Depends(get_db)
):
    token = _extract_token(request)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing token")

    user = auth.get_user_for_token(db, token)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return user


def require_admin(user=Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    return user
