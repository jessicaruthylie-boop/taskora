# Taskora database

![Taskora relationships](taskora-erd.png)

[Editable diagram](taskora.drawio) · [DBML](database.dbml)

```mermaid
erDiagram
    users {
      integer id PK
      text name
      text email UK
      text password_hash
      timestamptz created_at
      text role
      text position
    }
    tasks {
      integer id PK
      text title
      text description
      text status
      timestamptz deadline
      integer assignee_id FK
      timestamptz created_at
      timestamptz updated_at
      text review_status
      integer revision
    }
    subtasks {
      integer id PK
      integer task_id FK
      integer actor_id FK
      timestamptz created_at
      text title
      boolean done
    }
    deadline_requests {
      integer id PK
      integer task_id FK
      integer actor_id FK
      timestamptz created_at
      timestamptz proposed
      text reason
      text decision
      integer reviewer_id FK
      timestamptz decided_at
    }
    evidence {
      integer id PK
      integer task_id FK
      integer actor_id FK
      timestamptz created_at
      text name
      text media
      bytea data
      text preview
      integer revision
    }
    task_events {
      integer id PK
      integer task_id FK
      integer actor_id FK
      timestamptz created_at
      text role
      text kind
      json content
    }
    users ||--o{ tasks : assignee_id
    tasks ||--o{ subtasks : task_id
    users ||--o{ subtasks : actor_id
    tasks ||--o{ deadline_requests : task_id
    users ||--o{ deadline_requests : actor_id
    users |o--o{ deadline_requests : reviewer_id
    tasks ||--o{ evidence : task_id
    users ||--o{ evidence : actor_id
    tasks ||--o{ task_events : task_id
    users ||--o{ task_events : actor_id
```

Every child belongs to one task and has an initiating user. Extension reviewers remain null until resolution. User deletion is restricted while assigned. Confirmed task deletion cascades to all four child tables, including evidence and activity. Attachment bytes are stored privately in PostgreSQL. The timeline is task-scoped, not a permanent compliance archive.

Migration 0002 keeps existing accounts as members. It maps legacy dates to 23:59 Asia/Jakarta, preserving local calendar days. Deadlines and creation times are timezone-aware. SQLAlchemy updates tasks.updated_at on task edits. Downgrade discards collaboration rows, roles and clock times. Back up before any downgrade.

Reviews, notes and messages are typed task_events. The author ID comes from the session and the role is captured at write time. Evidence is grouped by task revision. Submission advances the revision and locks further uploads until revision is requested. Reassignment advances the counter and invalidates pending decisions. Members assigned later can read that task's earlier history. Unrelated members cannot open the workspace.

Migration 0003 adds nullable users.position and backfills the four demo profiles. It grants no permissions. New demo installations populate the field during seeding.

Migration 0004 updates the manager role to project_manager in users and task_events, and renames the demo email to projectmanager@taskora.com. User IDs, password hashes and task references are preserved.
