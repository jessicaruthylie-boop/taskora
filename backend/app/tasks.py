from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.auth import Db, current_user
from app.models import Task, User
from app.schemas import TaskCreate, TaskOut, TaskPatch, UserOut

router = APIRouter(dependencies=[Depends(current_user)], tags=["workspace"])
TaskId = Annotated[int, Path(ge=1, le=2147483647)]
tasks = select(Task).options(joinedload(Task.assignee))


def find_task(db: Db, task_id: int) -> Task:
    task = db.scalar(tasks.where(Task.id == task_id))
    if task is None:
        raise HTTPException(404, "Task not found.")
    return task


def save(db: Db, task: Task, values: dict) -> TaskOut:
    if "assignee_id" in values:
        user = db.get(User, values.pop("assignee_id"))
        if user is None:
            raise HTTPException(422, {"assignee_id": "Select an existing user."})
        task.assignee = user
    for field, value in values.items():
        setattr(task, field, value)
    db.add(task)
    db.flush()
    result = TaskOut.model_validate(task)
    db.commit()
    return result


@router.get("/users", response_model=list[UserOut])
def users(db: Db):
    return db.execute(select(User.id, User.name).order_by(User.name, User.id)).all()


@router.get("/tasks", response_model=list[TaskOut])
def list_tasks(db: Db):
    return db.scalars(tasks.order_by(Task.id.desc())).all()


@router.get("/tasks/{id}", response_model=TaskOut)
def get_task(id: TaskId, db: Db):
    return find_task(db, id)


@router.post("/tasks", status_code=201)
def create_task(data: TaskCreate, db: Db) -> TaskOut:
    return save(db, Task(), data.model_dump())


@router.patch("/tasks/{id}")
def update_task(id: TaskId, data: TaskPatch, db: Db) -> TaskOut:
    return save(db, find_task(db, id), data.model_dump(exclude_unset=True))


@router.delete("/tasks/{id}", status_code=204)
def delete_task(id: TaskId, db: Db):
    db.delete(find_task(db, id))
    db.commit()
