from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import User
from app.models import Task

app = FastAPI(title="Taskora API", version="0.1.0")


@app.get("/api/health", tags=["system"])
def health() -> dict[str, str]:
    """Report process availability without checking the database."""
    return {"status": "ok"}


@app.get("/api/ready", tags=["system"])
def ready(session: Session = Depends(get_session)) -> dict[str, str]:
    try:
        session.execute(select(User.id).limit(1))
        session.execute(select(Task.id).limit(1))
    except SQLAlchemyError:
        raise HTTPException(503, "Database unavailable") from None
    return {"status": "ready"}
