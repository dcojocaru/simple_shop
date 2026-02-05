from __future__ import annotations

import hashlib
import os
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models

DEFAULT_ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@example.com")
DEFAULT_ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")
SESSION_TTL_HOURS = int(os.getenv("SESSION_TTL_HOURS", "12"))


@dataclass
class AuthResult:
    token: str
    user: models.User


def hash_password(password: str, salt: str) -> str:
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120000)
    return digest.hex()


def verify_password(password: str, salt: str, password_hash: str) -> bool:
    return hash_password(password, salt) == password_hash


def create_user(db: Session, email: str, password: str, role: str) -> models.User:
    salt = secrets.token_hex(16)
    user = models.User(
        email=email,
        role=role,
        password_salt=salt,
        password_hash=hash_password(password, salt),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def ensure_default_admin(db: Session) -> models.User:
    existing = db.scalar(select(models.User).where(models.User.email == DEFAULT_ADMIN_EMAIL))
    if existing:
        return existing
    return create_user(db, DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_PASSWORD, role="admin")


def authenticate(db: Session, email: str, password: str) -> AuthResult | None:
    user = db.scalar(select(models.User).where(models.User.email == email))
    if not user:
        return None
    if not verify_password(password, user.password_salt, user.password_hash):
        return None
    token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=SESSION_TTL_HOURS)
    session = models.UserSession(user_id=user.id, token=token, expires_at=expires_at)
    db.add(session)
    db.commit()
    db.refresh(session)
    return AuthResult(token=token, user=user)


def get_user_for_token(db: Session, token: str) -> models.User | None:
    session = db.scalar(select(models.UserSession).where(models.UserSession.token == token))
    if not session:
        return None
    if session.expires_at < datetime.utcnow():
        db.delete(session)
        db.commit()
        return None
    return db.get(models.User, session.user_id)


def revoke_token(db: Session, token: str) -> None:
    session = db.scalar(select(models.UserSession).where(models.UserSession.token == token))
    if session:
        db.delete(session)
        db.commit()
