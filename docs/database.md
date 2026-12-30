# Taskora database

![Taskora ERD](taskora-erd.png)

[DBML](database.dbml) | [Editable diagram](taskora.drawio)

## Data model

```mermaid
erDiagram
    users ||--o{ tasks : assigned
    users {
        integer id PK
        text name
        text email UK
        text password_hash
        timestamptz created_at
    }
    tasks {
        integer id PK
        text title
        text description
        text status
        date deadline
        integer assignee_id FK
        timestamptz created_at
        timestamptz updated_at
    }
```

All columns are required. IDs are generated identities. Store normalized lowercase email with a unique constraint. Enforce nonblank trimmed titles and descriptions, and a status check for todo (default), in_progress or done. Allow duplicate titles. Index tasks.assignee_id, referencing users.id with ON DELETE RESTRICT. One user may have zero or many tasks. Each task has one user. Join users when reading tasks to avoid a separate query per row. Preserve calendar dates without UTC conversion. See [business rules](context.md) for Asia/Jakarta semantics.

Use now() for creation timestamps and initial updated_at. Set updated_at on each successful task edit in the backend. Store instants as timestamptz and serialize in UTC if exposed. Keep deadline as a date. Hard-delete confirmed tasks. The foreign key blocks deletion of assigned users. Timestamps are internal project choices for tracking changes.

The schema was reviewed in diagrams.net. The PNG captures that rendering. Compare it with migrations in Part 04 and verify the submission export in Part 10.
