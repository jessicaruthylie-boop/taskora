"""Private collaboration projections scoped to the authenticated assignee."""
from collections import Counter, defaultdict
from datetime import timedelta

from sqlalchemy import select

from app.chat_language import safe
from app.models import Event, Evidence, Extension, Subtask, User

PRIVATE = {
    "progress", "subtasks", "notes", "blockers", "no_update", "most_progress",
    "evidence", "missing_evidence", "unreviewed", "revision_required", "approved",
    "pending_review", "feedback", "activity", "discussion", "extensions",
    "deadline_changes", "instructions", "priority", "risk", "recommend", "report",
}


def period(q, now):
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    if any(word in q for word in ("week", "minggu")):
        return start - timedelta(days=start.weekday())
    if "today" in q or "hari ini" in q:
        return start
    return None


def checklists(db, ids):
    groups = defaultdict(list)
    for item in db.scalars(select(Subtask).where(Subtask.task_id.in_(ids)).order_by(Subtask.id)):
        groups[item.task_id].append(item)
    return groups


def collaboration(db, cards, kind, q, now, person=None):
    # IDs originate only from the server-scoped task query.
    by_id = {c.id: c for c in cards}
    ids = list(by_id)
    lines, included = [], set()

    def add(key, line):
        included.add(key)
        lines.append(f"#{key} · {safe(line)}")

    def stamp(value):
        return value.astimezone(now.tzinfo).strftime("%d %b %Y %H:%M WIB")

    if kind in ("progress", "subtasks"):
        groups = checklists(db, ids)
        for c in cards:
            items = groups[c.id]
            completed = sum(item.done for item in items)
            if items:
                c.progress = round(100 * completed / len(items))
            if kind == "subtasks":
                for item in items:
                    if not item.done:
                        add(c.id, item.title)
            else:
                add(c.id, f"Checklist: {completed}/{len(items)} ({c.progress}%)" if items else "No checklist. Progress unknown.")
    elif kind in ("evidence", "missing_evidence", "unreviewed"):
        files = db.execute(
            select(Evidence.task_id, Evidence.name, Evidence.created_at, Evidence.revision,
                   User.name.label("uploader"), User.id.label("uploader_id"))
            .join(User, Evidence.actor_id == User.id)
            .where(Evidence.task_id.in_(ids)).order_by(Evidence.id.desc())
        ).all()
        if kind == "missing_evidence":
            uploaded = {f.task_id for f in files}
            for key in ids:
                if key not in uploaded:
                    add(key, "No evidence uploaded")
        else:
            reviewed = set()
            if kind == "unreviewed":
                reviews = db.execute(select(Event.task_id, Event.content).where(
                    Event.task_id.in_(ids), Event.kind == "Work reviewed"))
                reviewed = {(key, body.get("revision")) for key, body in reviews}
            for f in files:
                if person and f.uploader_id != person:
                    continue
                if (f.task_id, f.revision) not in reviewed:
                    review = by_id[f.task_id].review
                    add(f.task_id, f"{f.name} · v{f.revision} · {f.uploader} · {stamp(f.created_at)} · task review: {review}")
    elif kind in ("pending_review", "approved", "revision_required"):
        for c in cards:
            if c.review == kind:
                add(c.id, kind.replace("_", " "))
    elif kind == "extensions":
        for ext, author in db.execute(select(Extension, User.name).join(User, Extension.actor_id == User.id)
                                      .where(Extension.task_id.in_(ids), Extension.decision == "pending")):
            add(ext.task_id, f"{author} · {stamp(ext.proposed)} · {ext.reason}")
    else:
        query = select(Event, User.name).join(User, Event.actor_id == User.id).where(Event.task_id.in_(ids))
        kinds = {"notes": "Progress note", "blockers": "Progress note", "no_update": "Progress note",
                 "most_progress": "Subtask completed", "discussion": "Comment", "instructions": "Comment",
                 "deadline_changes": "Deadline changed", "feedback": "Work reviewed"}
        if kind in kinds:
            query = query.where(Event.kind == kinds[kind])
        if kind in ("feedback", "instructions"):
            query = query.where(Event.role == "project_manager")
        if person and kind in ("activity", "notes"):
            query = query.where(Event.actor_id == person)
        since = period(q, now)
        if since:
            query = query.where(Event.created_at >= since, Event.created_at <= now)
        query = query.order_by(Event.created_at.desc(), Event.id.desc())
        if kind == "no_update":
            updated = {event.task_id for event, _ in db.execute(query)}
            for key in ids:
                if key not in updated:
                    add(key, "No progress note")
        elif kind == "most_progress":
            counts = Counter(event.task_id for event, _ in db.execute(query))
            for key, count in counts.items():
                if count == max(counts.values()):
                    add(key, f"{count} checklist completion events (repeated completions count)")
        else:
            latest = kind in ("feedback", "instructions") or any(w in q for w in ("terakhir", "latest", "last update"))
            for e, name in db.execute(query.limit(1 if latest else 12)):
                body = e.content
                if kind == "blockers":
                    detail = body.get("blockers", "")
                    if detail.strip().lower() in ("none", "tidak ada", "-", "no", ""):
                        continue
                elif e.kind == "Deadline changed":
                    from datetime import datetime
                    detail = " → ".join(stamp(datetime.fromisoformat(body[k])) for k in ("previous", "deadline") if body.get(k))
                else:
                    detail = " · ".join(f"{k}: {body[k]}" for k in
                                        ("message", "completed", "current", "blockers", "comment", "decision", "status", "title")
                                        if body.get(k))
                add(e.task_id, f"{stamp(e.created_at)} · {name} · {e.kind} · {detail[:300]}")
    return lines, [c for c in cards if c.id in included]
