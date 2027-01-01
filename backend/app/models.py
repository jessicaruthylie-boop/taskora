from datetime import datetime
from sqlalchemy import JSON, LargeBinary

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Identity, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    type_annotation_map = {str: Text(), datetime: DateTime(timezone=True)}


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    __table_args__ = (CheckConstraint("role IN ('project_manager','member')", name="user_role"),)
    role: Mapped[str] = mapped_column(server_default="member")
    name: Mapped[str]
    position: Mapped[str | None]
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    tasks: Mapped[list["Task"]] = relationship(back_populates="assignee", passive_deletes="all")


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint("review_status IN ('not_submitted','pending_review','revision_required','approved')", name="review_state"),
        CheckConstraint("title ~ '[^[:space:]]'", name="task_title_nonblank"),
        CheckConstraint("description ~ '[^[:space:]]'", name="task_description_nonblank"),
        CheckConstraint("status IN ('todo','in_progress','done')", name="task_status_valid"),
    )

    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    title: Mapped[str]
    description: Mapped[str]
    status: Mapped[str] = mapped_column(server_default="todo")
    deadline: Mapped[datetime]
    review_status: Mapped[str] = mapped_column(server_default="not_submitted")
    revision: Mapped[int] = mapped_column(server_default="0")
    assignee_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    assignee: Mapped[User] = relationship(back_populates="tasks")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now()
    )


class TaskRecord:
    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"), index=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Event(TaskRecord, Base):
    __tablename__ = "task_events"
    role: Mapped[str]
    kind: Mapped[str]
    content: Mapped[dict] = mapped_column(JSON)


class Subtask(TaskRecord, Base):
    __tablename__ = "subtasks"
    title: Mapped[str]
    done: Mapped[bool] = mapped_column(server_default="false")


class Extension(TaskRecord, Base):
    __tablename__ = "deadline_requests"
    proposed: Mapped[datetime]
    reason: Mapped[str]
    decision: Mapped[str] = mapped_column(server_default="pending")
    reviewer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    decided_at: Mapped[datetime | None]


class Evidence(TaskRecord, Base):
    __tablename__ = "evidence"
    name: Mapped[str]
    media: Mapped[str]
    data: Mapped[bytes] = mapped_column(LargeBinary, deferred=True)
    preview: Mapped[str]
    revision: Mapped[int]
