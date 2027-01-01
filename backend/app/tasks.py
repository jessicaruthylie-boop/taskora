from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.auth import Db, current_user
from app.models import Event, Extension, Task, User
from app.schemas import TaskCreate, TaskOut, TaskPatch, UserOut

router = APIRouter(tags=["workspace"])
TaskId = Annotated[int, Path(ge=1, le=2147483647)]
Actor = Annotated[User, Depends(current_user)]
tasks = select(Task).options(joinedload(Task.assignee))


def require(condition, message="Not authorized for this task.", code=403):
    if not condition:
        raise HTTPException(code, message)


def project_manager(actor):
    require(actor.role == "project_manager", "Project Manager access required.")


def find_task(db, task_id, lock=False):
    query = tasks.where(Task.id == task_id)
    if lock:
        query = query.with_for_update(of=Task)
    task = db.scalar(query)
    require(task, "Task not found.", 404)
    return task


def record(db, task, actor, kind, **content):
    db.add(Event(task_id=task.id, actor_id=actor.id, role=actor.role,
                 kind=kind, content=content))


def change_deadline(db, task, actor, deadline, reason):
    require(reason, "Explain the deadline change.", 422)
    record(db, task, actor, "Deadline changed", previous=task.deadline.isoformat(),
           deadline=deadline.isoformat(), reason=reason)
    task.deadline = deadline


def cancel_requests(db, task, actor):
    from datetime import datetime, timezone
    for req in db.scalars(select(Extension).filter_by(task_id=task.id, decision="pending")):
        req.decision = "superseded"
        req.reviewer_id = actor.id
        req.decided_at = datetime.now(timezone.utc)
        record(db, task, actor, "Extension superseded", request=req.id)


@router.get("/users", response_model=list[UserOut])
def users(db: Db, actor: Actor):
    return db.scalars(select(User).order_by(User.name, User.id)).all()


@router.get("/tasks", response_model=list[TaskOut])
def list_tasks(db: Db, actor: Actor):
    return db.scalars(tasks.order_by(Task.id.desc())).all()


@router.get("/tasks/{id}", response_model=TaskOut)
def get_task(id: TaskId, db: Db, actor: Actor):
    return find_task(db, id)


def assignee(db, user_id):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(422, {"assignee_id": "Select an existing user."})
    return user


@router.post("/tasks", status_code=201)
def create_task(data: TaskCreate, db: Db, actor: Actor) -> TaskOut:
    project_manager(actor)
    user = assignee(db, data.assignee_id)
    task = Task(**data.model_dump())
    db.add(task)
    db.flush()
    record(db, task, actor, "Task assigned", assignee=user.name,
           deadline=task.deadline.isoformat(), status=task.status)
    result = TaskOut.model_validate(task)
    db.commit()
    return result


@router.patch("/tasks/{id}")
def update_task(id: TaskId, data: TaskPatch, db: Db, actor: Actor) -> TaskOut:
    task = find_task(db, id, True)
    values = data.model_dump(exclude_unset=True)
    if actor.role != "project_manager":
        require(task.assignee_id == actor.id and set(values) == {"status"})
    reason = values.pop("deadline_reason", None)
    require(values, "Provide a task field.", 422)
    if "assignee_id" in values and values["assignee_id"] != task.assignee_id:
        user = assignee(db, values["assignee_id"])
        record(db, task, actor, "Task reassigned", previous=task.assignee.name, assignee=user.name)
        task.assignee = user
        task.review_status = "not_submitted"
        task.revision += 1
        cancel_requests(db, task, actor)
    if "deadline" in values and data.deadline != task.deadline:
        change_deadline(db, task, actor, data.deadline, reason)
        cancel_requests(db, task, actor)
    if "status" in values and data.status != task.status:
        record(db, task, actor, "Status changed", previous=task.status, status=data.status)
    for key in ("title", "description", "status"):
        if key in values:
            setattr(task, key, values[key])
    db.flush()
    result = TaskOut.model_validate(task)
    db.commit()
    return result


@router.delete("/tasks/{id}", status_code=204)
def delete_task(id: TaskId, db: Db, actor: Actor):
    project_manager(actor)
    db.delete(find_task(db, id, True))
    db.commit()
