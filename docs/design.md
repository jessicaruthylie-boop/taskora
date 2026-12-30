# Taskora design proposal

Part 02 · Awaiting review · [Responsive wireframes](wireframes.html) · [Editable ERD](taskora.drawio) · [Acceptance criteria](context.md)

## Screen map and flows

Use English interface copy for review. The brief leaves this choice open. A shared list is the only primary destination, so a sidebar would duplicate navigation.

- / redirects to /tasks. Check the session before rendering private data. If absent, open /login. A signed-in visitor to /login returns to /tasks.
- /login → labeled email and password → Sign in → /tasks. Allow paste and password managers. Keep the email on failure. Show “Email or password is incorrect” for invalid credentials.
- /tasks → All tasks, newest ID first. The header contains the Taskora wordmark and an account menu with Sign out. Show the title, description preview, status selector, assignee name, deadline and actions for each task. Open the title to see full text in the edit dialog.
- New task → default Todo → fill all fields → Create task. Title or row menu → Edit → prefilled form → Save changes. Load users on opening. If loading fails, retain input, disable save and offer Retry. If empty, explain that an account must be seeded.
- Select a status → lock that control during PATCH → replace the row with the server result. On failure keep the prior status and announce the error.
- Row menu → Delete → confirmation with title and ID to distinguish duplicates → Cancel (default focus) or Delete task. Remove only after success. On a stale 404 refresh the list and explain that the task no longer exists.
- Show “Loading tasks…” while fetching, “No tasks yet” when empty, and “Couldn't load tasks” with Retry on failure. Keep New task available in the empty state. Preserve form values on validation errors. Disable duplicate submission and announce success in a polite live region.

## Visual system

Adapt the UI UX Pro Max Productivity Tool profile to a flat black canvas. Use a teal period in the wordmark and one teal primary action per surface. Horizontal dividers separate tasks. Keep optional analytics, filters and AI outside the MVP layout.

| Token | Value |
| --- | --- |
| Canvas / surface / divider | #000000 / #121416 / #303438 |
| Text / secondary / input border | #F5F7FA / #ADB5BE / #78818B |
| Primary and focus / on-primary | #5EEAD4 / #000000 |
| Todo / In Progress / Done / danger | #ADB5BE / #FFD080 / #5EEAD4 / #FF9494 |
| Type | System sans, 32/40 heading, 16/24 body, 14/20 metadata, weights 400 and 600 |
| Geometry | 4 px base, 8/16/24/32 px gaps, 8 px radius, 44 px minimum controls, 8 px target spacing |

Use shadcn/ui Dialog, AlertDialog, DropdownMenu, Select, Input, Textarea and Button with Lucide Plus, ChevronDown and Ellipsis. Use a native date field. At 800 px and above use a table capped at 1080 px. Below 800 px stack records, keep actions visible, and use a full-width scrolling editor. Stack form fields below 560 px. Check 320, 390, 768, 1024 and 1440 px plus 200% zoom during implementation.

Provide a skip link, semantic headings, visible labels, text status names, accessible action names including task ID, and a 2 px teal focus outline with 3 px offset. Follow visual tab order. Trap focus inside dialogs, allow Escape and Cancel, restore focus to the trigger or next row after deletion. Link errors to fields and focus the first invalid field or a linked summary for multiple errors. Avoid motion. Wireframes show static states only.

## System and session

Browser (Next.js) → same-origin /api route forwarded to FastAPI → SQLAlchemy → PostgreSQL. Alembic manages schema changes. The forwarding layer preserves cookies and responses. FastAPI owns validation, authentication and business rules. No direct browser database access.

1. POST login with email and password. Verify the stored hash. Issue a signed JWT with user ID as sub and a proposed 30-minute expiry. Send it only in a host-only HttpOnly, SameSite=Lax cookie named taskora_session, Path=/api, Secure over HTTPS. Allow HTTP only for local development. This keeps tokens out of browser JavaScript and supports refresh.
2. Validate signature with a fixed algorithm, expiry and user on every protected call. Check the configured Origin on browser mutations including login and logout. Reject foreign origins and cross-site requests. Require JSON on body-bearing writes. Document trusted Origin and cookie handling in Postman.
3. GET /auth/me restores the current user. On protected 401 clear private client state and prompt for login. Treat network failures separately and offer Retry.
4. Logout expires the same cookie and clears cached data. No refresh tokens or server revocation list in the MVP. A copied token remains usable until expiry.

## Data model

```mermaid
erDiagram
    users ||--o{ tasks : assigned
    users {
        integer id PK
        text name
        text email UK
        text password_hash
    }
    tasks {
        integer id PK
        text title
        text description
        text status
        date deadline
        integer assignee_id FK
    }
```

All columns are required. IDs are generated identities. Store normalized lowercase email with a unique constraint. Enforce nonblank trimmed titles and descriptions, and a status check for todo (default), in_progress or done. Allow duplicate titles. Index tasks.assignee_id, referencing users.id with ON DELETE RESTRICT. One user may have zero or many tasks. Each task has one user. Join users when reading tasks to avoid a separate query per row. Preserve calendar dates without UTC conversion. See [business rules](context.md) for Asia/Jakarta semantics.

Open taskora.drawio in diagrams.net for online review and export to PDF or PNG. Check against migrations in Part 04. The editable source is not the final submission export.

## REST contract

Base path /api. JSON bodies and responses except 204. All routes require the session cookie except login and idempotent logout. No password hashes in responses.

| Method and path | Request | Success |
| --- | --- | --- |
| POST /auth/login | email, password | 200 User and Set-Cookie |
| GET /auth/me | — | 200 User |
| POST /auth/logout | — | 204 and expired cookie |
| GET /users | — | 200 User array ordered by name then ID |
| GET /tasks | — | 200 Task array ordered by descending ID, including [] |
| GET /tasks/{id} | — | 200 Task |
| POST /tasks | Task input | 201 Task |
| PATCH /tasks/{id} | One or more input fields | 200 updated Task |
| DELETE /tasks/{id} | — | 204 empty |

Task input example. Status may be omitted on create to use Todo. PATCH preserves omitted fields and rejects null, unknown fields and empty objects. A status-only change sends just the status field.

```json
{"title":"Review login","description":"Check keyboard flow","status":"in_progress","deadline":"2027-01-15","assignee_id":2}
```

Task response example. The nested assignee is also the User shape. Use its id to preselect the editor value.

```json
{"id":18,"title":"Review login","description":"Check keyboard flow","status":"in_progress","deadline":"2027-01-15","assignee":{"id":2,"name":"Ayu Putri"}}
```

Return 401 for invalid credentials or sessions, 403 for rejected origins, 404 for missing tasks, 422 for invalid input including unknown assignee, and 500 for unexpected failures without internal details. Roll back failed writes. Use a message and optional field map.

```json
{"message":"Check the highlighted fields.","fields":{"assignee_id":"Select an existing user."}}
```

Test authentication against AC-01–05, tasks against AC-06–15, assignment against AC-16–20 and quality against AC-21–27. Document each route in Postman during Part 05.
