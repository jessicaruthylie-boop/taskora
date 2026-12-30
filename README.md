# Taskora

Part 03 provides a Next.js startup page and a FastAPI health check. PostgreSQL, authentication and task management are planned for later parts.

## Local setup

Tested on Windows with Node.js 22.16.0, npm 10.9.2 and Python 3.14.3. Run the following from the repository root in PowerShell on a fresh checkout. If the Python launcher is unavailable, substitute the path to your Python executable.

```powershell
py -3.14 -m venv backend\.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Set-Location frontend
npm.cmd ci
```

The defaults work without environment files. To change the API destination, copy frontend/.env.example to frontend/.env.local before starting or building. The backend template reserves settings for later parts. Keep real secrets out of Git.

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
