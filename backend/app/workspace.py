from datetime import datetime, timezone
from typing import Annotated, Literal

from fastapi import APIRouter, Depends
from pydantic import StrictBool
from sqlalchemy import select

from app.auth import Db
from app.models import Event, Evidence, Extension, Subtask, Task, User
from app.schemas import AssigneeId, Deadline, Input, TaskOut, Text, UserOut
from app.tasks import Actor, TaskId, change_deadline, find_task, record, require, project_manager

router = APIRouter(prefix="/tasks/{id}", tags=["collaboration"])


def access(id: TaskId, actor: Actor, db: Db):
    task = find_task(db, id, True)
    require(actor.role == "project_manager" or actor.id == task.assignee_id)
    return task


Work = Annotated[Task, Depends(access)]


def member(actor, task):
    require(actor.id == task.assignee_id and actor.role == "member")


def child(db, model, task, key):
    obj = db.scalar(select(model).filter_by(id=key, task_id=task.id))
    require(obj, "Item not found.", 404)
    return obj


def finish(db, task, actor, kind, **details):
    record(db, task, actor, kind, **details)
    db.commit()
    return {"message": kind}


@router.get("/workspace")
def workspace(task: Work, db: Db):
    def rows(model):
        return db.scalars(select(model).filter_by(task_id=task.id).order_by(model.id)).all()

    checklist = rows(Subtask)
    done = sum(s.done for s in checklist)
    events = db.execute(select(Event, User).join(User).where(
        Event.task_id == task.id).order_by(Event.id.desc())).all()
    return {
        "task": TaskOut.model_validate(task),
        "subtasks": checklist,
        "completed": done,
        "remaining": len(checklist) - done,
        "percent": round(100 * done / len(checklist)) if checklist else 0,
        "requests": rows(Extension),
        "files": [{"id": f.id, "name": f.name, "media": f.media, "preview": f.preview,
                   "revision": f.revision, "actor_id": f.actor_id} for f in rows(Evidence)],
        "events": [{"id": e.id, "kind": e.kind, "content": e.content, "at": e.created_at,
                    "actor": UserOut.model_validate(u).model_copy(update={"role": e.role})}
                   for e, u in events],
    }


class Message(Input):
    message: Text


class Note(Input):
    completed: Text
    current: Text
    blockers: Text


class Item(Input):
    title: Text


class Toggle(Input):
    done: StrictBool


@router.post("/messages", status_code=201)
def message(data: Message, task: Work, actor: Actor, db: Db):
    return finish(db, task, actor, "Comment", **data.model_dump())


@router.post("/notes", status_code=201)
def note(data: Note, task: Work, actor: Actor, db: Db):
    member(actor, task)
    return finish(db, task, actor, "Progress note", **data.model_dump())


@router.post("/subtasks", status_code=201)
def add_item(data: Item, task: Work, actor: Actor, db: Db):
    db.add(Subtask(task_id=task.id, actor_id=actor.id, title=data.title))
    return finish(db, task, actor, "Subtask added", title=data.title)


@router.patch("/subtasks/{key}")
def toggle(key: TaskId, data: Toggle, task: Work, actor: Actor, db: Db):
    item = child(db, Subtask, task, key)
    item.done = data.done
    return finish(db, task, actor, "Subtask completed" if item.done else "Subtask reopened",
                  title=item.title)


@router.delete("/subtasks/{key}")
def remove(key: TaskId, task: Work, actor: Actor, db: Db):
    item = child(db, Subtask, task, key)
    db.delete(item)
    return finish(db, task, actor, "Subtask removed", title=item.title)


class Proposal(Input):
    proposed: Deadline
    reason: Text


class Decision(Input):
    decision: Literal["approved", "rejected"]


@router.post("/extensions", status_code=201)
def propose(data: Proposal, task: Work, actor: Actor, db: Db):
    member(actor, task)
    require(data.proposed > max(task.deadline, datetime.now(timezone.utc)),
            "Choose a future time beyond the current deadline.", 422)
    pending = db.scalar(select(Extension).filter_by(task_id=task.id, decision="pending"))
    require(not pending, "An extension is already pending.", 409)
    req = Extension(task_id=task.id, actor_id=actor.id, **data.model_dump())
    db.add(req)
    db.flush()
    return finish(db, task, actor, "Extension requested", request=req.id,
                  proposed=data.proposed.isoformat(), reason=data.reason)


@router.patch("/extensions/{key}")
def decide(key: TaskId, data: Decision, task: Work, actor: Actor, db: Db):
    project_manager(actor)
    req = child(db, Extension, task, key)
    require(req.decision == "pending", "Request already resolved.", 409)
    req.decision, req.reviewer_id = data.decision, actor.id
    req.decided_at = datetime.now(timezone.utc)
    if req.decision == "approved":
        require(req.proposed > req.decided_at, "Requested deadline has passed.", 409)
        change_deadline(db, task, actor, req.proposed, req.reason)
    return finish(db, task, actor, "Extension " + req.decision, request=key,
                  proposed=req.proposed.isoformat())


class Review(Input):
    revision: AssigneeId
    decision: Literal["approved", "revision_required"]
    comment: Text


@router.post("/submissions")
def submit(task: Work, actor: Actor, db: Db):
    member(actor, task)
    require(task.review_status in ("not_submitted", "revision_required"),
            "This submission is closed.", 409)
    revision = task.revision + 1
    require(db.scalar(select(Evidence.id).filter_by(task_id=task.id, revision=revision,
            actor_id=actor.id)), "Upload new evidence before submitting.", 409)
    task.revision, task.review_status = revision, "pending_review"
    return finish(db, task, actor, "Work submitted", revision=revision)


@router.post("/reviews")
def review(data: Review, task: Work, actor: Actor, db: Db):
    project_manager(actor)
    require(task.review_status == "pending_review" and task.revision == data.revision,
            "Submission changed. Refresh the workspace.", 409)
    task.review_status = data.decision
    return finish(db, task, actor, "Work reviewed", **data.model_dump())
