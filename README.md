![Taskora - Assign tasks, track progress and review work](docs/taskora-banner.svg)

# Taskora

![Next.js](https://img.shields.io/badge/Next.js-18181B?logo=nextdotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-245489?logo=typescript&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-00695C?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-314F70?logo=postgresql&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-optional-405B36?logo=ollama&logoColor=white)

Taskora is a shared task manager built for the PT Moonlay Technologies developer internship test. Project Managers assign work and review submissions. Members track progress, request more time and share evidence in the same workspace.

[Install locally](#local-setup) &middot; [Demo accounts](#demo-access) &middot; [Try the workflow](#collaboration-walkthrough) &middot; [Test the API](#backend-authentication-and-api-testing) &middot; [Ask Taskora](#ask-taskora)

## Application preview

![Project Manager dashboard showing team progress, assignees, task statuses and deadlines](docs/images/dashboard.png)

<details>
<summary>View sign-in, task details and the AI assistant</summary>

### Sign in

![Taskora email and password sign-in form](docs/images/login.png)

### Task details

![Task overview with separate task and review statuses and tabs for progress, evidence, discussion and activity](docs/images/workspace.png)

### AI assistant

![Ask Taskora with shortcuts for priorities, overdue tasks and team workload](docs/images/assistant.png)

</details>

Screenshots use synthetic data. A fresh installation seeds demo accounts. Create a task to start exploring.

## Features

| Area | What you can do |
| --- | --- |
| Core task management | Sign in as a Project Manager to create, edit and delete tasks. Choose an assignee from the user API and move tasks from To do through In progress to Done. |
| Shared dashboard | Search by title or assignee, filter by status and see team progress and overdue work. |
| Collaboration | Track subtasks, discuss work, request deadline extensions and review the activity timeline. |
| Evidence and review | Submit files for approval or revision. Review status stays separate from task status. |
| Optional local AI | Ask read-only questions in English or Indonesian. The main application works without Ollama. |

## Reviewer resources

| Reviewer resource | Location |
| --- | --- |
| Application | [Frontend](frontend/) · [Backend](backend/) |
| API examples | [Postman collection](docs/Taskora.postman_collection.json) · [API reference](docs/api.md) |
| Database | [ERD image](docs/taskora-erd.png) · [Editable diagram](docs/taskora.drawio) · [Schema notes](docs/database.md) |
| Verification | [Acceptance checks](docs/verification.md) · [QA history](docs/qa.md) |
| Optional AI bonus | [Ask Taskora setup and examples](#ask-taskora) |

## Local setup

Tested on Windows with PowerShell, Node.js 22.16.0, npm 10.9.2, Python 3.14.3 and PostgreSQL 17. Start PostgreSQL on 127.0.0.1 port 5432 and have the local postgres administrator password available. Clone the repository or extract the source archive. Run each block from the project root unless stated otherwise. Stop on any error.

If you are starting from GitHub, run these commands once.

```powershell
git clone https://github.com/jessicaruthylie-boop/taskora.git
Set-Location taskora
```

Install the backend and frontend dependencies.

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

**Existing development database.** Before upgrading from revision 0003, rename the manager password key in backend/.env to PROJECT_MANAGER_PASSWORD without changing its value. Migration 0004 updates the demo login to projectmanager@taskora.com while retaining its password and task assignments. Skip the helper. Use [backend/.env.example](backend/.env.example) as a template only if you have no local .env. Set DATABASE_URL to a dedicated PostgreSQL database, generate a JWT_SECRET with at least 32 random bytes and choose distinct PROJECT_MANAGER_PASSWORD and DEMO_PASSWORD values. Back up existing data before migrating. Changing .env does not reset existing password hashes.

### Set demo passwords before the first seed

For a fresh local review database, replace these two entries in `backend/.env` after setup. Leave `JESSICA_PASSWORD` unset. Keep the generated `DATABASE_URL` and `JWT_SECRET` unchanged.

```dotenv
PROJECT_MANAGER_PASSWORD=123456
DEMO_PASSWORD=12345
```

These public examples are for a disposable local demo only. Never use them on a shared or deployed server. If you keep the generated passwords, use those for login and Postman instead.

**Both paths.** Apply the four Alembic migrations and seed the demo accounts. Seeding preserves accounts that already exist.

```powershell
Push-Location backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m alembic check
.\.venv\Scripts\python.exe -m app.seed
Pop-Location
```

### Demo access

After [starting both services](#start-both-services), open [Sign in](http://localhost:3000/login). Use the email as the username. Start with **Project Manager** to test all task operations.

These passwords work only if you [set the demo passwords](#set-demo-passwords-before-the-first-seed) before creating the accounts. Existing accounts retain their original passwords.

| Email | Position | Access | Demo password |
| --- | --- | --- | --- |
| `projectmanager@taskora.com` | Project Manager | Project Manager | `123456` |
| `jessica@taskora.com` | Frontend Developer | Member | `12345` |
| `nia@taskora.com` | QA Engineer | Member | `12345` |
| `raka@taskora.com` | Backend Developer | Member | `12345` |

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

1. Sign in as Project Manager. Select **New task**, enter a title and description, select Jessica and set a future deadline in WIB. Edit the description, change the status and reload to check persistence.
2. In a separate private window, sign in as Jessica. Open the task title. Request an extension, add a checklist item, post progress or exchange comments.
3. Upload a PNG, JPEG or PDF of at most 5 MiB in Evidence. Explicitly submit it for review. Upload alone never marks work Done.
4. Refresh the Project Manager workspace. Decide the extension, review the submission and check Activity. Revision requests require new evidence. Review approval and task status are independent.
5. A different member can still see basic shared details but cannot read the private collaboration records. Use the Project Manager account to cancel or confirm deletion of the demo task.

## Backend authentication and API testing

Import [Taskora API](docs/Taskora.postman_collection.json) into Postman. Keep both services running and cookies enabled. Set the following collection variables locally. Never export populated secrets or session cookies.

Open the collection's **Variables** tab. The login requests already include the email addresses.

| Variable | Local demo value |
| --- | --- |
| baseUrl | http://localhost:3000/api |
| origin | http://localhost:3000 |
| projectManagerPassword | `123456` |
| demoPassword | `12345` |

For custom credentials, enter the Project Manager's actual password for `projectManagerPassword` and Jessica's for `demoPassword`. On first seed, Jessica uses `JESSICA_PASSWORD` if set, otherwise `DEMO_PASSWORD`.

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

The optional assistant uses [Qwen2.5 1.5B](https://ollama.com/library/qwen2.5:1.5b) through the local [Ollama chat API](https://docs.ollama.com/api/chat). No cloud key is required. Run the backend migration through revision 0004 with `alembic upgrade head` and seed the demo accounts with `python -m app.seed` from the configured backend environment. The rest of Taskora runs independently.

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

Use an existing title or ID. Duplicate titles require an ID. Project Managers can ask about team workload, approvals, deadline requests, evidence and private activity. Members see the shared general task list and can retrieve collaboration data only for their current assignments. The job position is informational. Role checks use the stored system role. Attachments are metadata only. The assistant does not inspect file contents. No action in the chat changes a task.

### Limits

- Ask one question at a time. Small models can misread names, pronouns and compound filters. Rephrase or specify an exact title or #ID. A follow-up reuses filters, not a saved snapshot. There is no persistent chat history.
- Deadlines use Asia/Jakarta. Weeks start Monday. A seven-day window starts now. Done tasks never count as overdue. An empty checklist has unknown progress. Weekly checklist activity counts completion events, including repeats.
- Reports combine current status with events since local midnight or Monday. Recommendations use the next 48 hours, late work, recent notes, blockers, checklist completion and reviews. Counts do not measure effort or employee performance. Risk indicators are estimates.
- Local inference may take longer on first use. The HTTPX timeout is 18 seconds per model call. Check Ollama and retry on 503. A per-process limit allows 30 questions per account in 60 seconds. No distributed quota or automatic refresh is provided. The rest of Taskora remains usable independently.

## Project structure

```text
frontend/
  src/app/          Next.js routes and global styles
  src/components/   Shared UI, collaboration workspace and assistant
  src/lib/          API client, session sync and utilities
backend/
  app/              FastAPI routes, SQLAlchemy models and demo seed
  alembic/          PostgreSQL schema migrations
  tests/            Backend test suite
docs/               ERD, API reference, Postman collection and QA notes
```

## Author

[Jessica Ruth Abigael](https://github.com/jessicaruthylie-boop)
