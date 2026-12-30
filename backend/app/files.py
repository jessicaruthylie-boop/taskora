from io import BytesIO
from pathlib import Path
from urllib.parse import quote

from fastapi import HTTPException, Request, Response
from PIL import Image
from pypdf import PdfReader

from app.auth import Db
from app.models import Evidence
from app.tasks import Actor, TaskId, require
from fastapi import APIRouter
from app.workspace import Work, child, finish, member

router = APIRouter(prefix="/tasks/{id}", tags=["evidence"])

LIMIT = 5 * 1024 * 1024
TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
         ".pdf": "application/pdf"}


def validate(data, media):
    try:
        if media == "application/pdf":
            if not data.startswith(b"%PDF-") or not data.rstrip().endswith(b"%%EOF"):
                raise ValueError
            reader = PdfReader(BytesIO(data), strict=True)
            if reader.is_encrypted or not reader.pages or len(reader.pages) > 100:
                raise ValueError
            if any(key in reader.root_object for key in ("/OpenAction", "/AA", "/Names")):
                raise ValueError
            return (reader.pages[0].extract_text() or "No selectable text.")[:1500].replace("\x00", "")
        with Image.open(BytesIO(data), formats=["PNG", "JPEG"]) as image:
            if image.width * image.height > 12000000 or image.get_format_mimetype() != media:
                raise ValueError
            if getattr(image, "n_frames", 1) != 1:
                raise ValueError
            image.verify()
        with Image.open(BytesIO(data), formats=["PNG", "JPEG"]) as image:
            image.load()
        return ""
    except Exception:
        raise HTTPException(422, "Unsupported, damaged or unsafe file.") from None


@router.post("/evidence", status_code=201)
async def upload(name: str, request: Request, task: Work, actor: Actor, db: Db):
    member(actor, task)
    require(task.review_status in ("not_submitted", "revision_required"), "Review is closed.", 409)
    require(0 < len(name) <= 150 and name.isprintable() and not any(c in name for c in "/\\:"),
            "Invalid filename.", 422)
    media = TYPES.get(Path(name).suffix.lower())
    require(media and request.headers.get("content-type") == media,
            "Use a PNG, JPEG or PDF with the matching extension.", 415)
    data = bytearray()
    async for chunk in request.stream():
        require(len(data) + len(chunk) <= LIMIT, "Maximum file size is 5 MiB.", 413)
        data.extend(chunk)
    payload = bytes(data)
    from starlette.concurrency import run_in_threadpool
    preview = await run_in_threadpool(validate, payload, media)
    revision = task.revision + 1
    db.add(Evidence(name=name, media=media, task_id=task.id, actor_id=actor.id,
                    preview=preview, data=payload, revision=revision))
    return finish(db, task, actor, "Evidence uploaded", name=name, revision=revision)


@router.get("/evidence/{key}")
def download(key: TaskId, task: Work, db: Db):
    file = child(db, Evidence, task, key)
    return Response(file.data, media_type=file.media, headers={
        "Content-Disposition": "attachment; filename*=UTF-8''" + quote(file.name, safe=""),
        "X-Content-Type-Options": "nosniff",
        "Content-Security-Policy": "default-src 'none'; sandbox",
    })
