# Taskora API

GET /api/ready requires no credentials or body. It reads both tables and returns 200 with `{"status":"ready"}` or 503 with `{"message":"Database unavailable"}`. No task data or connection details are returned.

Part 03 startup check: unauthenticated GET /api/health has no request body and returns 200 with `{"status":"ok"}`. It checks process availability only. Include this supporting route in Postman alongside the planned application routes below.

## REST contract

Base path /api. Health, readiness, login and idempotent logout are public. Other routes require the taskora_session HttpOnly cookie scoped to /api. All writes require Origin matching APP_ORIGIN (default http://localhost:3000). Cross-site writes return 403. Send application/json on login, creation and edits or receive 415. Login returns 503 if JWT_SECRET is missing or too short. Logout clears the browser cookie. Tokens already copied remain valid until expiry.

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

## Endpoint examples and validation

The test requires login, task CRUD, status changes and user listing. The exact route names are project choices. Session restoration and logout support the cookie design. A single PATCH accepts both general edits and status changes. No query parameters are required.

| Endpoint | Purpose and sample request | Response example | Expected client errors |
| --- | --- | --- | --- |
| POST /auth/login | Validate email and nonempty password. `{"email":"ayu@example.com","password":"<demo-password>"}` | 200 `{"id":2,"name":"Ayu Putri"}` with session cookie | 401, 403, 422 |
| GET /auth/me | Restore session, no body | 200 `{"id":2,"name":"Ayu Putri"}` | 401 |
| POST /auth/logout | End local session, no body | 204, expired cookie, no body | 403 |
| GET /users | Populate assignee selector, no body | 200 `[{"id":2,"name":"Ayu Putri"}]` | 401 |
| GET /tasks | List shared tasks, no body | 200 `[]` or an array of Task objects | 401 |
| GET /tasks/18 | Read details, no body | 200 Task example above | 401, 404, 422 |
| POST /tasks | Create using Task input above | 201 Task example above | 401, 403, 422 |
| PATCH /tasks/18 | Set status with `{"status":"in_progress"}` | 200 Task example above | 401, 403, 404, 422 |
| DELETE /tasks/18 | Permanently remove task, no body | 204, no body | 401, 403, 404, 422 |

IDs must be positive integers. Trim and normalize email, preserve password input exactly. Trim title and description and reject whitespace-only values. Require an existing assignee, a valid YYYY-MM-DD date and a supported status per [database rules](database.md). IDs and timestamps are server-managed. Never accept nested assignee writes. Return the same 401 message for unknown email and incorrect password. Postman should retain the login cookie for protected calls. Include the configured Origin on writes. See [session design](architecture.md).
