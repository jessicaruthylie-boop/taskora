# Taskora

Next.js forwards requests to FastAPI for PostgreSQL-backed shared tasks and cookie-based JWT authentication.

## Workspace

Start both services as described below. Open http://localhost:3000/login and sign in with a seeded account and its private password from backend/.env. Use localhost consistently so the browser origin matches APP_ORIGIN. Earlier local preview data is ignored.

## Local setup

Tested on Windows with Node.js 22.16.0, npm 10.9.2 and Python 3.14.3. Run the following from the repository root in PowerShell on a fresh checkout. If the Python launcher is unavailable, substitute the path to your Python executable.

```powershell
py -3.14 -m venv backend\.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Set-Location frontend
npm.cmd ci
```

The startup page and process health check work without environment files. To change the API destination, copy frontend/.env.example to frontend/.env.local before starting or building. Keep real secrets out of Git.

## Local database

Use PostgreSQL 17 on 127.0.0.1 port 5432. From the repository root, after installing the backend dependencies, run the following in PowerShell.

```powershell
Set-Location backend
.\.venv\Scripts\python.exe setup_local.py
```

Enter the postgres administrator password privately when prompted. Run setup only once. It creates a dedicated taskora_app login and taskora database, then uses backend/.env for generated local credentials. It refuses to overwrite an existing file, role or database. For an existing installation, configure DATABASE_URL, DEMO_PASSWORD and a distinct SUPERVISOR_PASSWORD manually using .env.example as a guide. Never commit .env.

After provisioning, run these commands from backend. Stop if a command fails.

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

For jessica@taskora.com, use JESSICA_PASSWORD when set, otherwise use DEMO_PASSWORD. Changing local settings alone does not reset an existing password hash.

The other local demo accounts are raka@taskora.com and nia@taskora.com. Each uses the initial DEMO_PASSWORD with a separate Argon2id hash. Reseeding preserves existing accounts. Run tests only on this local development database. Test rows are rolled back. Restart FastAPI after changing environment settings and check [database readiness](http://127.0.0.1:8000/api/ready).

## Collaboration walkthrough

1. For an existing installation, update dependencies, set a distinct random SUPERVISOR_PASSWORD in backend/.env, run Alembic upgrade head and seed again. Migration 0002 adds roles and collaboration tables without resetting existing accounts.
2. Sign in as supervisor@taskora.com with SUPERVISOR_PASSWORD. Create a task for Jessica with a WIB deadline. The supervisor can manage all tasks.
3. Use a separate private browser window for jessica@taskora.com with JESSICA_PASSWORD (or DEMO_PASSWORD if unset). Open the task title. Request an extension in Overview, record work in Progress, or exchange messages in Discussion.
4. Upload PNG, JPEG or PDF in Evidence, then explicitly submit. Use Refresh workspace on the supervisor side. Decide the extension and review the numbered submission. Requesting revisions requires new evidence for the next submission. Approval never changes the task status automatically.
5. Verify both identities in Activity. Signing in as a different member still shows basic task data but restricts the collaboration workspace.

## Backend authentication and API testing

New installations generate JWT_SECRET during setup. For an existing backend/.env without JWT_SECRET, add a locally generated random secret of at least 32 bytes. Never share it. The default session lasts 30 minutes. APP_ORIGIN defaults to http://localhost:3000 without a trailing slash. Use this exact origin in the browser and on API writes. Use HTTPS origins outside local development.

With the database seeded, run the backend as shown below. Import [Taskora API](docs/Taskora.postman_collection.json) into Postman. Set demoPassword to JESSICA_PASSWORD (or DEMO_PASSWORD if unset) and supervisorPassword to SUPERVISOR_PASSWORD locally. Select a small local PNG in the Upload request (Body > binary). Keep both variables private. Keep the collection's shared password value empty. Leave the cookie jar enabled and run the collection in order. The requests pick an assignee, create a sample task, update and delete it, then verify that logout returns the client to an unauthenticated state. Do not export populated credentials or cookies.

From backend, run `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` for database and API tests. See [request and response examples](docs/api.md).

## Start both services

Open two PowerShell terminals at the repository root. Start FastAPI in the first one.

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Start Next.js in the second one.

```powershell
Set-Location frontend
npm.cmd run dev
```

Open [Taskora](http://localhost:3000). Both the [forwarded route](http://localhost:3000/api/health) and [direct route](http://127.0.0.1:8000/api/health) should return `{"status":"ok"}`. This check does not require a database. Stop each server with Ctrl+C.

From frontend, run `npm.cmd run lint`, `npm.cmd run typecheck` and `npm.cmd run build`. Use `npm.cmd start` to test the production build after stopping the development server.

See the [roadmap](docs/roadmap.md), [architecture](docs/architecture.md) and [API contract](docs/api.md).
