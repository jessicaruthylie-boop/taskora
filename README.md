# Taskora

The project includes a Next.js startup page, FastAPI health checks and PostgreSQL setup scripts. Login and task endpoints are planned for Part 05.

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

Enter the postgres administrator password privately when prompted. Run setup only once. It creates a dedicated taskora_app login and taskora database, then uses backend/.env for generated local credentials. It refuses to overwrite an existing file, role or database. For an existing installation, configure DATABASE_URL and DEMO_PASSWORD manually using .env.example as a guide. Never commit .env.

After provisioning, run these commands from backend. Stop if a command fails.

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The local demo accounts are ayu@example.com, raka@example.com and nia@example.com. Each uses the initial DEMO_PASSWORD with a separate Argon2id hash. Reseeding preserves existing accounts. Run tests only on this local development database. Test rows are rolled back. Restart FastAPI after changing environment settings and check [database readiness](http://127.0.0.1:8000/api/ready).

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

Open [Taskora](http://localhost:3000) and select **Check API health**. Both the [forwarded route](http://localhost:3000/api/health) and [direct route](http://127.0.0.1:8000/api/health) should return `{"status":"ok"}`. This check does not require a database. Stop each server with Ctrl+C.

From frontend, run `npm.cmd run lint`, `npm.cmd run typecheck` and `npm.cmd run build`. Use `npm.cmd start` to test the production build after stopping the development server.

See the [roadmap](docs/roadmap.md), [architecture](docs/architecture.md) and [API contract](docs/api.md).
