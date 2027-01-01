# Taskora architecture

```mermaid
flowchart LR
  A[Browser] --> B[Next.js UI]
  B -->|Same-origin JSON and cookie| C[Next.js API forwarding]
  C --> D[FastAPI routes]
  D --> E[Authentication and Pydantic validation]
  E --> F[Task rules and SQLAlchemy session]
  F --> G[(PostgreSQL)]
  H[Alembic] --> G
```

## Repository structure

```text
frontend/
  src/app/          login and tasks routes
  src/components/   shared controls, task editor and list
  src/lib/          HTTP client and API types
backend/
  app/
    main.py         application entry
    auth.py         login, session validation and logout
    db.py           settings, engine and sessions
    models.py       SQLAlchemy entities
    schemas.py      Pydantic contracts
    tasks.py        shared list, assignment and task changes
    workspace.py    collaboration and review rules
    files.py        evidence validation and downloads
    chat*.py        language model, authorized queries and reports
    seed.py         demo users and professional positions
  alembic/          schema migrations
  tests/            endpoint and persistence tests
docs/               design and contracts
```

Use a single Axios client with relative /api URLs. Keep transient form state in React. FastAPI validates all writes, including assignee existence, and commits once per successful request. Roll back failures. Use the [API contract](api.md) and [database rules](database.md). The diagrams in [design.md](design.md) map user actions to requests.

Keep DATABASE_URL, JWT_SECRET, APP_ORIGIN and session settings in backend environment variables. Only the server needs the forwarding target API_INTERNAL_URL. Provide placeholders in example files. Never expose secrets in public frontend variables, logs or version control. Hash seed passwords using Argon2id and verify through a maintained library. The authenticated database user determines permissions. Shared task metadata is readable by everyone signed in. The collaboration dependency checks the current assignment or Project Manager role and locks the parent task during changes. Events and changes commit together. Files are bounded binary requests stored in PostgreSQL, with authorized downloads only.

## System and session

Browser (Next.js) → same-origin /api route forwarded to FastAPI → SQLAlchemy → PostgreSQL. Alembic manages schema changes. The forwarding layer preserves cookies and responses. FastAPI owns validation, authentication and business rules. No direct browser database access.

1. POST login with email and password. Verify the stored hash. Issue a signed JWT with user ID as sub and a proposed 30-minute expiry. Send it only in a host-only HttpOnly, SameSite=Lax cookie named taskora_session, Path=/api, Secure over HTTPS. Allow HTTP only for local development. This keeps tokens out of browser JavaScript and supports refresh.
2. Validate signature with a fixed algorithm, expiry and user on every protected call. Check the configured Origin on browser mutations including login and logout. Reject foreign origins and cross-site requests. Require JSON on body-bearing writes. Document trusted Origin and cookie handling in Postman.
3. GET /auth/me restores the current user. On protected 401 clear private client state and prompt for login. Treat network failures separately and offer Retry.
4. Logout expires the same cookie and clears cached data. No refresh tokens or server revocation list in the MVP. A copied token remains usable until expiry.

## Ask Taskora

The browser sends the current question and optional prior filters to FastAPI. Authentication and the per-user quota run before inference. The local classifier sees the question and a static instruction set. It never receives database credentials, session cookies, prior conversations or the user table. The backend combines validated intent with explicit dates, negation and names. The previous filter is a hint, never a permission.

The public projection selects shared fields. For collaboration the database role and current assignee constrain task IDs before loading related rows. PostgreSQL holds a shared row lock while those rows are collected. Only authorized excerpts or computed recommendation candidates may enter a second local selection step. The response uses validated indexes, deterministic numbers and text rendered by React. No generated SQL or file bytes enter the pipeline. Read-only reports require no new persistence beyond the user position.
