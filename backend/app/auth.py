from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session, settings
from app.models import User
from app.schemas import Login, UserOut

router = APIRouter(tags=["authentication"])
Db = Annotated[Session, Depends(get_session)]
COOKIE = "taskora_session"
hasher = PasswordHash.recommended()
dummy_hash = hasher.hash("unused verification placeholder")


def signing_key() -> str:
    secret = settings.jwt_secret
    if not secret or len(secret.get_secret_value()) < 32:
        raise HTTPException(503, "Authentication is not configured.")
    return secret.get_secret_value()


def current_user(db: Db, token: Annotated[str | None, Cookie(alias=COOKIE)] = None) -> User:
    unauthorized = HTTPException(401, "Sign in required.")
    if not token:
        raise unauthorized
    try:
        claims = jwt.decode(token, signing_key(), algorithms=["HS256"],
                            options={"require": ["sub", "exp"]})
        user_id = int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized from None
    user = db.get(User, user_id)
    if not user:
        raise unauthorized
    return user


@router.post("/auth/login", response_model=UserOut)
def login(data: Login, response: Response, db: Db):
    user = db.scalar(select(User).where(User.email == data.email.strip().lower()))
    valid = hasher.verify(data.password.get_secret_value(), user.password_hash if user else dummy_hash)
    if not user or not valid:
        raise HTTPException(401, "Email or password is incorrect.")
    lifetime = timedelta(minutes=settings.session_minutes)
    token = jwt.encode(
        {"sub": str(user.id), "exp": datetime.now(timezone.utc) + lifetime},
        signing_key(), algorithm="HS256",
    )
    response.set_cookie(COOKIE, token, path="/api", httponly=True, samesite="lax",
                        secure=settings.app_origin.startswith("https://"),
                        max_age=int(lifetime.total_seconds()))
    return user


@router.get("/auth/me", response_model=UserOut)
def me(user: Annotated[User, Depends(current_user)]):
    return user


@router.post("/auth/logout", status_code=204)
def logout(response: Response):
    response.delete_cookie(COOKIE, path="/api", httponly=True, samesite="lax",
                           secure=settings.app_origin.startswith("https://"))
