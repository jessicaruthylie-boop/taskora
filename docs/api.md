# Taskora API

GET /api/ready requires no credentials or body. It checks the users and tasks tables and returns 200 with `{"status":"ready"}` or 503 with `{"message":"Database unavailable"}`. No task data or connection details are returned.

Startup check: unauthenticated GET /api/health has no request body and returns 200 with `{"status":"ok"}`. It checks process availability only. The Postman collection includes this route.

## REST contract

Base path /api. Health, readiness, login and idempotent logout are public. Other routes require the taskora_session HttpOnly cookie scoped to /api. All writes require Origin matching APP_ORIGIN (default http://localhost:3000). Cross-site writes return 403. Use application/json on writes except logout, DELETE and raw evidence uploads. Send {} to submit. Login returns 503 if JWT_SECRET is missing or too short. Logout clears the browser cookie. Tokens already copied remain valid until expiry.

Import the [Postman Collection](Taskora.postman_collection.json) using the [setup instructions](../README.md#backend-authentication-and-api-testing).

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
{"title":"Review login","description":"Check keyboard flow","status":"in_progress","deadline":"2031-01-01T15:00:00+07:00","assignee_id":2}
```

Task response example. The nested assignee is also the User shape. Use its id to preselect the editor value.

```json
{"id":18,"review_status":"not_submitted","revision":0,"title":"Review login","description":"Check keyboard flow","status":"in_progress","deadline":"2031-01-01T15:00:00+07:00","assignee":{"id":2,"name":"Jessica","role":"member"}}
```

Return 401 for invalid credentials or sessions, 403 for rejected origins, 404 for missing tasks, 422 for invalid input including unknown assignee, and 500 for unexpected failures without internal details. Roll back failed writes. Use a message and optional field map.

```json
{"message":"Check the highlighted fields.","fields":{"assignee_id":"Select an existing user."}}
```

Test authentication against AC-01–05, tasks against AC-06–15, assignment against AC-16–20 and quality against AC-21–27. Use the Project Manager account for full CRUD.

## Endpoint examples and validation

The test requires login, task CRUD, status changes and user listing. The exact route names are project choices. Session restoration and logout support the cookie design. A single PATCH accepts both general edits and status changes. No query parameters are required.

| Endpoint | Purpose and sample request | Response example | Expected client errors |
| --- | --- | --- | --- |
| POST /auth/login | Validate email and nonempty password. `{"email":"jessica@taskora.com","password":"<demo-password>"}` | 200 `{"id":2,"name":"Jessica","role":"member"}` with session cookie | 401, 403, 422 |
| GET /auth/me | Restore session, no body | 200 `{"id":2,"name":"Jessica","role":"member"}` | 401 |
| POST /auth/logout | End local session, no body | 204, expired cookie, no body | 403 |
| GET /users | Populate assignee selector, no body | 200 `[{"id":2,"name":"Jessica","role":"member"}]` | 401 |
| GET /tasks | List shared tasks, no body | 200 `[]` or an array of Task objects | 401 |
| GET /tasks/18 | Read details, no body | 200 Task example above | 401, 404, 422 |
| POST /tasks | Create using Task input above | 201 Task example above | 401, 403, 422 |
| PATCH /tasks/18 | Set status with `{"status":"in_progress"}` | 200 Task example above | 401, 403, 404, 422 |
| DELETE /tasks/18 | Permanently remove task, no body | 204, no body | 401, 403, 404, 422 |

IDs must be positive integers. Trim and normalize email, preserve password input exactly. Trim title and description and reject whitespace-only values. Require an existing assignee, an ISO 8601 timestamp with UTC offset and a supported status per [database rules](database.md). IDs and timestamps are server-managed. Never accept nested assignee writes. Return the same 401 message for unknown email and incorrect password. Postman should retain the login cookie for protected calls. Include the configured Origin on writes. See [session design](architecture.md).

## Collaboration extension

All authenticated users see basic tasks and the assignee list. Users include role (`project_manager` or `member`). Project Managers create, edit, reassign and delete tasks. Assigned members may PATCH only status. Direct deadline changes require deadline_reason. Existing timestamps are returned as ISO instants. The UI shows WIB, flags unfinished tasks due within 24 hours and distinguishes overdue work. Other members cannot read private collaboration data.

Every path below is relative to /api/tasks/{id}. PM = Project Manager, M = currently assigned member. A successful write returns a message object. Refresh GET /workspace after changes. The [collection](Taskora.postman_collection.json) contains concrete requests and responses for every operation.

| Method | Suffix | Access | Body / successful response |
| --- | --- | --- | --- |
| GET | /workspace | PM, M | 200 task, subtasks, completed, remaining, percent, requests, files and newest-first events with actor, at, kind and content |
| POST | /messages | PM, M | message → 201 |
| POST | /notes | M | completed, current, blockers → 201 |
| POST | /subtasks | PM, M | title → 201 |
| PATCH | /subtasks/{key} | PM, M | done (boolean) → 200 |
| DELETE | /subtasks/{key} | PM, M | empty → 200 |
| POST | /extensions | M | proposed (future timestamp after deadline), reason → 201 |
| PATCH | /extensions/{key} | PM | decision approved or rejected → 200 |
| POST | /evidence?name=proof.png | M | raw image/png, image/jpeg or application/pdf → 201 |
| GET | /evidence/{key} | PM, M | 200 binary attachment with nosniff |
| POST | /submissions | M | {} with new evidence available → 200 |
| POST | /reviews | PM | revision, comment and decision approved or revision_required → 200 |

Review states are not_submitted, pending_review, revision_required and approved. Reassignment resets review and supersedes pending extensions. The activity feed stores review decisions and progress notes in PostgreSQL. Submission freezes the current evidence revision. The workspace refreshes on open, write or explicit refresh.

Files are limited to 5 MiB each. PNG and JPEG are decoded for validation with a 12 megapixel ceiling. PDF preview uses up to 1500 characters from page one. Encrypted PDFs, documents over 100 pages and certain active document features are rejected. No antivirus component is included. Use trusted demo files.

Errors include 401 missing session, 403 wrong role or origin, 404 unknown task or unrelated child ID, 409 stale decision or invalid review transition, 413 oversized upload, 415 unsupported media and 422 invalid request. Never send actor IDs, roles or timestamps on behalf of another user.

## POST /api/chat

Authenticated session cookie, configured Origin and application/json required. The body accepts a trimmed question of 1?500 characters and optional context copied from the preceding response. Filters are revalidated and never establish access. Unknown top-level fields are rejected.

```json
{"question":"Which ones are unfinished?","context":{"person_id":1,"task_id":null,"kind":"all"}}
```

Example response for one fictional matching row

```json
{"answer":"Unfinished: 1.\n#12 Review login ? 01/01/2031 15:00 WIB","summary":"Unfinished: 1.","cards":[{"id":12,"title":"Review login","status":"todo","deadline":"2031-01-01T15:00:00+07:00","assignee":"Jessica","assignee_id":1,"progress":null,"review":null}],"context":{"person_id":1,"task_id":null,"kind":"unfinished"}}
```

Plain text answers are always present. Cards contain typed task references. A null percentage is unknown. Restricted or empty results omit private cards. Members can query shared task fields, with private projections scoped to assigned tasks. Team workload requires a Project Manager. Unsupported questions, clarification and read-only guidance return 200. Authentication, origin, media type, validation, rate limit and provider failures return 401, 403, 415, 422, 429 and 503 respectively. Postman examples run after login with local Ollama available.
