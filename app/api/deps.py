from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db


def require_token(x_api_token: str = Header(default="")):
    if x_api_token != settings.api_token:
        raise HTTPException(status_code=401, detail="invalid token")


def db_session() -> Session:
    yield from get_db()
