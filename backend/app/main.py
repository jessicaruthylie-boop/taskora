from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app import auth, chat, files, tasks, workspace
from app.db import get_session, settings
from app.models import Task, User

app = FastAPI(title="Taskora API", version="0.1.0")
app.include_router(auth.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(tasks.router, prefix="/api")
app.include_router(workspace.router, prefix="/api")
app.include_router(files.router, prefix="/api")


@app.middleware("http")
async def browser_policy(request: Request, call_next):
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        if (request.headers.get("origin") != settings.app_origin
                or request.headers.get("sec-fetch-site") == "cross-site"):
            return JSONResponse({"message": "Untrusted origin."}, status_code=403)
        if request.method in {"POST", "PATCH", "PUT"} and request.url.path != "/api/auth/logout" and not request.url.path.endswith("/evidence"):
            if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
                return JSONResponse({"message": "Expected application/json."}, status_code=415)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


def invalid(fields):
    return JSONResponse({"message": "Check the highlighted fields.", "fields": fields}, 422)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return invalid({str(e["loc"][-1]): e["msg"] for e in exc.errors()})


@app.exception_handler(HTTPException)
async def http_error(request, exc):
    if isinstance(exc.detail, dict):
        return invalid(exc.detail)
    return JSONResponse({"message": exc.detail}, exc.status_code, headers=exc.headers)


@app.exception_handler(Exception)
async def unexpected_error(request, exc):
    return JSONResponse({"message": "Unexpected server error."}, 500)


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
