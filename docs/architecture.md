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

## Proposed structure for Part 03

```text
frontend/
  src/app/          login and tasks routes
  src/components/   shared controls, task editor and list
  src/lib/          HTTP client and API types
backend/
  app/
    main.py         application entry
    api/            auth, users and tasks routes
    core/           settings and authentication
    db/             connection and session lifecycle
    models/         SQLAlchemy entities
    schemas/        Pydantic request and response types
    services/       task rules and authentication operations
  alembic/          schema migrations
  tests/            endpoint and persistence tests
docs/               design and contracts
```

Use a single Axios client with relative /api URLs. Keep transient form state in React. FastAPI validates all writes, including assignee existence, and commits once per successful request. Roll back failures. Use the [API contract](api.md) and [database rules](database.md). The diagrams in [design.md](design.md) map user actions to requests.

Keep DATABASE_URL, JWT_SECRET, APP_ORIGIN and session settings in backend environment variables. Only the server needs the forwarding target API_INTERNAL_URL. Provide placeholders in example files. Never expose secrets in public frontend variables, logs or version control. Hash seed passwords using Argon2id and verify through a maintained library. The authenticated database user determines permissions. Shared task metadata is readable by everyone signed in. The collaboration dependency checks the current assignment or supervisor role and locks the parent task during changes. Events and changes commit together. Files are bounded binary requests stored in PostgreSQL, with authorized downloads only.

## System and session

Browser (Next.js) → same-origin /api route forwarded to FastAPI → SQLAlchemy → PostgreSQL. Alembic manages schema changes. The forwarding layer preserves cookies and responses. FastAPI owns validation, authentication and business rules. No direct browser database access.

1. POST login with email and password. Verify the stored hash. Issue a signed JWT with user ID as sub and a proposed 30-minute expiry. Send it only in a host-only HttpOnly, SameSite=Lax cookie named taskora_session, Path=/api, Secure over HTTPS. Allow HTTP only for local development. This keeps tokens out of browser JavaScript and supports refresh.
2. Validate signature with a fixed algorithm, expiry and user on every protected call. Check the configured Origin on browser mutations including login and logout. Reject foreign origins and cross-site requests. Require JSON on body-bearing writes. Document trusted Origin and cookie handling in Postman.
3. GET /auth/me restores the current user. On protected 401 clear private client state and prompt for login. Treat network failures separately and offer Retry.
4. Logout expires the same cookie and clears cached data. No refresh tokens or server revocation list in the MVP. A copied token remains usable until expiry.
