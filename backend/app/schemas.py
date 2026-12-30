import re
from datetime import datetime
from typing import Annotated, Literal

from pydantic import (
    AwareDatetime, BaseModel, BeforeValidator, ConfigDict, EmailStr, Field, SecretStr,
    StringConstraints, model_validator,
)


def timestamp(value):
    if not isinstance(value, str) or not re.match(r"^\d{4}-\d{2}-\d{2}T", value):
        raise ValueError("Use an ISO timestamp with timezone.")
    return value


Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, pattern=r"^[^\x00]+$")]
Status = Literal["todo", "in_progress", "done"]
Deadline = Annotated[AwareDatetime, BeforeValidator(timestamp)]
AssigneeId = Annotated[int, Field(strict=True, ge=1, le=2147483647)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Login(Input):
    email: EmailStr
    password: SecretStr = Field(min_length=1, max_length=1024)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    role: str


class TaskCreate(Input):
    title: Text
    description: Text
    status: Status = "todo"
    deadline: Deadline
    assignee_id: AssigneeId


class TaskPatch(Input):
    deadline_reason: Text | None = None
    title: Text | None = None
    description: Text | None = None
    status: Status | None = None
    deadline: Deadline | None = None
    assignee_id: AssigneeId | None = None

    @model_validator(mode="before")
    @classmethod
    def require_changes(cls, data):
        if isinstance(data, dict) and (not data or None in data.values()):
            raise ValueError("Provide at least one field and omit unchanged fields. Null is invalid.")
        return data


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    status: Status
    deadline: datetime
    review_status: str
    revision: int
    assignee: UserOut
