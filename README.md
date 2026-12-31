# Taskora

A shared task manager built with Next.js, TypeScript, FastAPI and PostgreSQL for the PT Moonlay Technologies developer internship test.

**Start with the supervisor account** to exercise all required features. Create a task, choose an assignee from the API, edit its fields, change its status and delete it. All signed-in users see the shared list. Work review and the local AI assistant are optional extensions.

| Reviewer resource | Location |
| --- | --- |
| Application | [Frontend](frontend/) · [Backend](backend/) |
| API examples | [Postman collection](docs/Taskora.postman_collection.json) · [API reference](docs/api.md) |
| Database | [ERD image](docs/taskora-erd.png) · [Editable diagram](docs/taskora.drawio) · [Schema notes](docs/database.md) |
| Verification | [Acceptance checks](docs/verification.md) · [QA history](docs/qa.md) |
| Optional AI bonus | [Ask Taskora setup and examples](#ask-taskora) |

## Local setup

Tested on Windows with PowerShell, Node.js 22.16.0, npm 10.9.2, Python 3.14.3 and PostgreSQL 17. Start PostgreSQL on 127.0.0.1 port 5432 and have the local postgres administrator password available. Run each block from the extracted project root unless stated otherwise. Stop on any error.

```powershell
py -3.14 -m venv backend\.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Push-Location frontend
npm.cmd ci
Pop-Location
```

If the Python launcher is unavailable, use the full path to your Python executable instead of `py -3.14`.

## Local database

**Fresh installation.** Do not copy the example environment file first. Run the setup helper once and enter the local postgres password privately at the terminal prompt.

```powershell
.\backend\.venv\Scripts\python.exe backend\setup_local.py
```

The helper creates a dedicated taskora_app login, the taskora database and a private backend/.env with randomly generated credentials. It stops if the file, database or role already exists. Never commit or share that file.

**Existing development database.** Skip the helper. Use [backend/.env.example](backend/.env.example) as a template only if you have no local .env. Set DATABASE_URL to a dedicated PostgreSQL database, generate a JWT_SECRET with at least 32 random bytes and choose distinct SUPERVISOR_PASSWORD and DEMO_PASSWORD values. Back up existing data before migrating. Changing .env does not reset existing password hashes.

**Both paths.** Apply the three Alembic migrations and seed the demo accounts. Seeding preserves accounts that already exist.

```powershell
Push-Location backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe -m app.seed
Pop-Location
```

### Demo access

Use the value of the named variable in your own backend/.env. The variable name itself is not a password.

| Account | Position | Access | Password source on first seed |
| --- | --- | --- | --- |
| supervisor@taskora.com | Project Manager | Supervisor | SUPERVISOR_PASSWORD |
| jessica@taskora.com | Frontend Developer | Member | JESSICA_PASSWORD if set, otherwise DEMO_PASSWORD |
| nia@taskora.com | QA Engineer | Member | DEMO_PASSWORD |
| raka@taskora.com | Backend Developer | Member | DEMO_PASSWORD |

## Start both services

Open two terminals at the project root. Start FastAPI in the first.

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Start Next.js in the second.

```powershell
Set-Location frontend
npm.cmd run dev
```

Open [Taskora login](http://localhost:3000/login). Use localhost consistently. Check [database readiness](http://localhost:3000/api/ready) for a ready response. [Process health](http://127.0.0.1:8000/api/health) alone does not confirm PostgreSQL connectivity. Stop each service with Ctrl+C.

APP_ORIGIN defaults to http://localhost:3000 without a trailing slash. The default session lasts 30 minutes. For a different API address, copy [frontend/.env.example](frontend/.env.example) to frontend/.env.local and adjust API_INTERNAL_URL before starting or building. Restart services after configuration changes. Keep secrets on the backend.

## Collaboration walkthrough

1. Sign in as supervisor. Select **New task**, enter a title and description, select Jessica and set a future deadline in WIB. Edit the description, change the status and reload to check persistence.
2. In a separate private window, sign in as Jessica. Open the task title. Request an extension, add a checklist item, post progress or exchange comments.
3. Upload a PNG, JPEG or PDF of at most 5 MiB in Evidence. Explicitly submit it for review. Upload alone never marks work Done.
4. Refresh the supervisor workspace. Decide the extension, review the submission and check Activity. Revision requests require new evidence. Review approval and task status are independent.
5. A different member can still see basic shared details but cannot read the private collaboration records. Use the supervisor account to cancel or confirm deletion of the demo task.

## Backend authentication and API testing

Import [Taskora API](docs/Taskora.postman_collection.json) into Postman. Keep both services running and cookies enabled. Set the following collection variables locally. Never export populated secrets or session cookies.

| Variable | Local value |
| --- | --- |
| baseUrl | http://localhost:3000/api |
| origin | http://localhost:3000 |
| supervisorPassword | Supervisor password |
| demoPassword | Jessica's password |

In **Upload > Body > binary**, select the included `docs/taskora-erd.png` as a sample file. Start Ollama for the four assistant requests or skip those requests for core-only verification. Run in order against a development database. The collection creates and removes a sample task. The final 401 after logout is expected. The assistant follow-up consumes a temporary collection variable from the previous request.

### Local checks

Use a dedicated, freshly seeded development database. Tests use transactions and synthetic fixtures. Stop the frontend development server before building in the same directory.

```powershell
Push-Location backend
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Pop-Location
Push-Location frontend
npm.cmd run lint
npm.cmd run typecheck
npm.cmd run build
Pop-Location
```

See [architecture](docs/architecture.md), [roadmap](docs/roadmap.md) and [verification notes](docs/verification.md). This is a local technical-test project. Use HTTPS, secret management and a production deployment review before exposing it publicly.

## Ask Taskora

The optional assistant uses [Qwen2.5 1.5B](https://ollama.com/library/qwen2.5:1.5b) through the local [Ollama chat API](https://docs.ollama.com/api/chat). No cloud key is required. Run the backend migration through revision 0003 with `alembic upgrade head` and seed the demo accounts with `python -m app.seed` from the configured backend environment. The rest of Taskora runs independently.

### Local setup

1. Start PostgreSQL, FastAPI and Next.js as described above. Install Ollama or use its official Windows portable archive. Keep the Ollama service on 127.0.0.1 port 11434. For a standard installation, start Ollama and run `ollama pull qwen2.5:1.5b` once.
2. For this project's portable Windows setup, extract the executable and lib directory into `%LOCALAPPDATA%\TaskoraAI`. If the service is already running, skip startup. Otherwise run these commands in a dedicated PowerShell window and keep it open.

```powershell
$dir = Join-Path $env:LOCALAPPDATA 'TaskoraAI'
$env:OLLAMA_MODELS = Join-Path $dir 'models'
$env:OLLAMA_HOST = '127.0.0.1:11434'
$env:OLLAMA_NO_CLOUD = '1'
& "$dir\ollama.exe" serve
```

3. In a second PowerShell window, download the model once if missing.

```powershell
& "$env:LOCALAPPDATA\TaskoraAI\ollama.exe" pull qwen2.5:1.5b
```

4. Sign in with either role. Select **Ask Taskora** next to the task heading, or the speech bubble on mobile. Try the suggested questions or enter `Siapa assignee dari task Review login?` using an existing task title. English labels and bilingual questions are supported. Answers use English or Indonesian templates. The dialog keeps up to ten exchanges and passes the most recent filter context. Clear or close it to forget that context.

### How it works

Ask Taskora is a read-only project assistant. Next.js and Axios call FastAPI with the existing session cookie. The server checks the JWT and database identity before calling Qwen locally through HTTPX. Pydantic restricts the classification and response schema. The server resolves people, exact titles and numeric task IDs, then runs fixed SQLAlchemy queries against PostgreSQL. No model output runs as SQL, commands, Markdown or HTML.

The backend computes all counts, WIB deadlines and checklist percentages. The model may select excerpts from recent authorized discussion and activity or prioritize server-generated suggestions by index. It cannot supply the facts or alter the actions. The UI distinguishes recommendations from snapshots. If selection fails, the backend uses a short deterministic selection. The primary classifier must be available.

Use the existing backend environment settings shown in `backend/.env.example`. The model and localhost URL are fixed in `app/chat_language.py`. No extra application environment variable is required. The portable runtime uses the shell variables above. Do not enter secrets into questions or free-text task fields.

### Examples

| Indonesian | English |
| --- | --- |
| Tampilkan semua task yang statusnya belum selesai. | Which tasks are still open? |
| Berapa jumlah task yang sudah selesai? | How many tasks have been completed? |
| Tugas apa saja yang deadlinenya hari ini? | Which tasks are due today? |
| Siapa assignee dari task Review login? | Who owns Review login? |
| Apa saja tugas Jessica? | What tasks are assigned to Jessica? |
| Mana yang belum selesai? | Which ones are unfinished? |
| Kapan deadline tugas tersebut? | What are their deadlines? |
| Apa jabatan Jessica? | What is Jessica's job title? |
| Tugas apa yang perlu diprioritaskan? | Which tasks should I prioritize? |
| Ringkas diskusi pada task #12 | Summarize the discussion on task #12 |
| Buat laporan mingguan | Summarize my progress this week. |

Use an existing title or ID. Duplicate titles require an ID. Supervisors can ask about team workload, approvals, deadline requests, evidence and private activity. Members see the shared general task list and can retrieve collaboration data only for their current assignments. The job position is informational. Role checks use the stored system role. Attachments are metadata only. The assistant does not inspect file contents. No action in the chat changes a task.

### Limits

- Ask one question at a time. Small models can misread names, pronouns and compound filters. Rephrase or specify an exact title or #ID. A follow-up reuses filters, not a saved snapshot. There is no persistent chat history.
- Deadlines use Asia/Jakarta. Weeks start Monday. A seven-day window starts now. Done tasks never count as overdue. An empty checklist has unknown progress. Weekly checklist activity counts completion events, including repeats.
- Reports combine current status with events since local midnight or Monday. Recommendations use the next 48 hours, late work, recent notes, blockers, checklist completion and reviews. Counts do not measure effort or employee performance. Risk indicators are estimates.
- Local inference may take longer on first use. The HTTPX timeout is 18 seconds per model call. Check Ollama and retry on 503. A per-process limit allows 30 questions per account in 60 seconds. No distributed quota or automatic refresh is provided. The rest of Taskora remains usable independently.
