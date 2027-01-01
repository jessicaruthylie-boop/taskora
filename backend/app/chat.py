"""Read-only assistant. Context carries filters, never permissions or row contents."""
import re
from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select
from sqlalchemy.orm import load_only

from app.auth import Db
from app.models import Task, User
from app.tasks import Actor
from app.chat_insights import WORKLOAD, highlights, insights, workload
from app.chat_collaboration import PRIVATE, collaboration
from app.chat_language import Context, Intent, classify, limit, refine, safe, sensitive

router = APIRouter(tags=["assistant"])
WIB = timezone(timedelta(hours=7))


class Question(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    question: str = Field(min_length=1, max_length=500)
    context: Context | None = None


class Card(BaseModel):
    id: int
    title: str
    status: Literal["todo", "in_progress", "done"]
    deadline: datetime
    assignee_id: int
    assignee: str
    review: str | None = None
    progress: int | None = Field(None, ge=0, le=100)


class Answer(BaseModel):
    answer: str
    cards: list[Card] = Field(default_factory=list)
    context: Context | None = None
    summary: str | None = None


def card(task, name):
    return Card(id=task.id, title=safe(task.title), deadline=task.deadline.astimezone(WIB),
                status=task.status, assignee_id=task.assignee_id, assignee=safe(name))


def task_filter(kind, now):
    day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week = day - timedelta(days=day.weekday())
    days = timedelta(days=1)
    ranges = {
        "due_today": (day, day + days), "tomorrow": (day + days, day + 2 * days),
        "seven_days": (now, now + 7 * days), "this_week": (week, week + 7 * days),
    }
    if kind in ranges:
        start, end = ranges[kind]
        return (Task.deadline >= start) & (Task.deadline < end)
    if kind in ("todo", "in_progress", "done", "completed_count"):
        return Task.status == ("done" if kind == "completed_count" else kind)
    if kind == "overdue":
        return (Task.deadline < now) & (Task.status != "done")
    if kind == "nearest":
        return (Task.deadline >= now) & (Task.status != "done")
    if kind == "unfinished":
        return Task.status != "done"
    return True


def identify(db, q, intent, kind, actor_id, context):
    task = re.search(r"#(\d{1,9})\b", q)
    title = re.search(r'["“]([^"”]+)["”]', q)
    title = title[1] if title else intent.title.strip(' "?')
    if kind in {"assignee", "details", "remaining"} or (kind in PRIVATE and re.search(r'(?:task|tugas)\s+["“A-Z]|#\d|(?:dari|pada|untuk|for|of|on) (?:the )?(?:task|tugas) ', q)):
        explicit = re.search(r"\b(?:task|tugas)\s+(.+?)[?.!]*$", q, re.I)
        if explicit and not task and not re.match(r"(tersebut|itu|ini|saya|yang)\b", explicit[1], re.I):
            title = explicit[1].strip(' "[]“”')
        elif not title or title.casefold() not in q.casefold() or title.casefold() == q.casefold():
            title = ""
    else:
        title = ""
    if kind == "assignee":
        english = re.search(r"(?:who owns|who is the assignee (?:of|for)|who is responsible for|who is assigned to)\s+(?:the )?(?:task )?(.+?)[?.!]*$", q, re.I)
        if english:
            title = english[1].strip(' "[]“”')
    follow = context and re.search(r"tersebut|tadi|mereka|itu\b|mana yang|which (ones|of)|their|those|them\b|its\b|that task|dari tadi", q, re.I)
    result = Context(kind=kind)
    if follow:
        result.person_id, result.task_id = context.person_id, context.task_id
        if re.search("deadline|due date", q, re.I) and kind in ("all", "unsupported", "due_today", "details", "remaining", "nearest"):
            result.kind = context.kind
    if task:
        if not int(task[1]):
            return Answer(answer="Invalid task ID.")
        result.task_id = int(task[1])
    elif title and title.casefold() in q.casefold():
        matches = db.scalars(select(Task.id).where(func.lower(Task.title) == func.lower(title))).all()
        if not matches:
            return Answer(answer="Task tidak ditemukan. Check the exact title or use #ID.")
        if len(matches) > 1:
            return Answer(answer="Multiple matches. Specify the ID task: " + ", ".join(f"#{i}" for i in matches))
        result.task_id = matches[0]
    if kind in ("assignee", "details", "remaining") and not result.task_id:
        return Answer(answer="Please provide the exact task title or #ID.")
    if result.task_id:
        return result
    if kind == "unsupported":
        return result
    if kind not in WORKLOAD and not (kind == "pending_review" and "my review" in q.lower()) and re.search(r"\b(saya|milikku|my|me|mine|i am)\b", q, re.I):
        result.person_id = actor_id
        return result
    people = db.execute(select(User.id, User.name)).all()
    names = [p.id for p in people if any(re.search(r"\b"+re.escape(part)+r"\b", q, re.I) for part in p.name.split())]
    full = [p.id for p in people if p.name.casefold() in q.casefold()]
    names = full if len(full) == 1 and len(names) == 1 else names
    if len(names) > 1:
        return Answer(answer="Which team member? Please give one full name.")
    if names:
        result.person_id = names[0]
    elif (intent.person and intent.person.casefold() in q.casefold()
          and intent.person.lower() not in ("team", "tim", "all", "everyone", "saya", "me", "members", "project manager", "project_manager", "my", "i", "the team", "member", "user", "you", "them")) or re.search(
            r"(?:assigned to|dikerjakan oleh|milik|dikerjakan|tugas|tasks for)\s+(?!yang\b|hari\b|selesai\b|besok\b|tersebut\b|tim\b)[A-Z][a-z]+[?.!]*$", q):
        if not follow and kind not in WORKLOAD:
            return Answer(answer="Unknown team member. Please check the name.")
    return result


@router.post("/chat")
def chat(data: Question, db: Db, actor: Actor) -> Answer:
    limit(actor.id)
    q = data.question
    if sensitive(q):
        return Answer(answer="Please ask about tasks without secrets or system instructions.")
    if re.search(r"\b(delete|create|remove|assign|reassign|approve|change|modify|hapus|buatkan task|buat tugas|ubah|ganti|setujui|pindahkan|execute|drop|update task|mark .*done|reject|edit|tambah(kan)?|perbarui|tolak|tandai|update the|set deadline)\b", q, re.I):
        return Answer(answer="Read only. Use the authorized Taskora interface to make changes.")
    actor_id = actor.id
    db.close()
    intent = classify(q)
    kind = refine(q, intent)
    if kind == "change":
        return Answer(answer="Read only. Use the authorized Taskora interface to make changes.")
    ctx = identify(db, q, intent, kind, actor_id, data.context)
    if isinstance(ctx, Answer):
        return ctx
    kind = ctx.kind
    if kind == "unsupported":
        return Answer(answer="Tanyakan tentang tugas tim. Please ask about tasks, deadlines or progress.")
    now = datetime.now(WIB)
    query = select(Task, User.name).join(Task.assignee)
    if kind in PRIVATE:
        project_manager = db.scalar(select(User.role).where(User.id == actor_id)) == "project_manager"
        if not project_manager:
            query = query.where(Task.assignee_id == actor_id)
        query = query.with_for_update(read=True, of=Task)
    else:
        columns = [Task.id, Task.title, Task.assignee_id, Task.deadline, Task.status]
        if kind == "details":
            columns.append(Task.description)
        query = query.options(load_only(*columns))
    if kind in WORKLOAD and db.scalar(select(User.role).where(User.id == actor_id)) != "project_manager":
        return Answer(answer="Team workload reports require Project Manager access.")
    if ctx.person_id and kind not in WORKLOAD:
        query = query.where(Task.assignee_id == ctx.person_id)
    if ctx.task_id:
        query = query.where(Task.id == ctx.task_id)
    if kind == "position":
        profile = db.execute(select(User.name, User.position).where(User.id == ctx.person_id)).first()
        return Answer(answer=f"{safe(profile.name)} · {safe(profile.position or 'Position not recorded')}" if profile else "Please specify a team member.")
    query = query.where(task_filter(kind, now)).order_by(Task.deadline, Task.id)
    if kind in ("completed_count", "total"):
        count = db.scalar(select(func.count()).select_from(query.order_by(None).subquery()))
        label = "Task selesai" if kind == "completed_count" else "Total tasks"
        return Answer(answer=f"{label}: {count}.", context=ctx)
    if kind == "nearest":
        query = query.limit(1)
    rows = db.execute(query).all()
    if kind in WORKLOAD:
        return Answer(answer=workload(db, kind, [card(t, name) for t, name in rows], now))
    if kind == "team_progress":
        completed = sum(t.status == "done" for t, _ in rows)
        return Answer(answer=f"Task completion: {completed}/{len(rows)} ({completed/len(rows):.1%}). This measures tasks, not subtasks." if rows else "No tasks to measure.")
    if not rows:
        return Answer(answer="No matching tasks / Tidak ada tugas yang cocok.", context=ctx)
    cards = [card(t, name) for t, name in rows]
    if kind in PRIVATE:
        for c, (task, _) in zip(cards, rows):
            c.review = task.review_status
        if kind in ("priority", "recommend", "risk", "report"):
            text, picks = insights(db, cards, kind, q.lower(), now)
            return Answer(answer=text, cards=picks, context=ctx)
        lines, matched = collaboration(db, cards, kind, q.lower(), now, ctx.person_id)
        if kind in ("discussion", "activity") and len(lines) > 1:
            db.close()
            lines = highlights(lines, "an extractive recap of recent discussion or activity")
            lines.insert(0, "Selected highlights · newest first")
        return Answer(answer="\n".join(lines) or "No matching records in your authorized tasks.",
                      cards=matched, context=ctx)
    first = cards[0]
    if kind == "assignee":
        text = f"Assignee: {first.assignee}."
    elif kind == "details":
        text = safe(rows[0][0].description)
    elif kind == "remaining":
        diff = first.deadline - now
        minutes = int(abs(diff.total_seconds()) // 60)
        text = "Completed" if first.status == "done" else f"{minutes//60}h {minutes%60}m " + ("remaining" if diff.total_seconds() >= 0 else "overdue")
    else:
        text = f"{kind.replace('_', ' ').capitalize()}: {len(cards)}."
    lines = [f"#{c.id} {c.title} · {c.deadline:%d/%m/%Y %H:%M} WIB" for c in cards]
    return Answer(answer="\n".join([text, *lines]), cards=cards, context=ctx, summary=text)
