# Taskora — Project Context

Taskora is a simple web application for managing shared tasks, responsibilities, progress, and deadlines. It is the project for the PT Moonlay Technologies Fullstack Developer Intern application.

## Source and mandatory requirements

The primary source is *Technical Test Software Developer Intern.pdf*, titled *Front-End & Back-End Developer Intern Technical Test*. The original was read from `C:\Users\lenovo\Downloads\Technical Test Software Developer Intern.pdf` outside the repository.

| Source | Company requirement |
| --- | --- |
| Page 1, frontend | Use React with Next.js. Provide simple login, a list of all tasks, creation, editing, deletion, status changes, and an assignee dropdown populated from the user API. Keep the interface minimalist and easy to use. Hardcoded login users are allowed. |
| Page 1, task data | Each task includes at least a title, description, status, deadline, and assignee displayed by user name. Todo, In Progress, and Done are examples. |
| Pages 1–2, backend | Use Python with FastAPI or Flask, or Go with Gin, Echo, or Fiber. Provide JWT authentication, task CRUD endpoints, and a user list endpoint. Store all application data in PostgreSQL. |
| Page 2, database | Include a user table and a relationship linking tasks to their assignees. |
| Pages 2–3, deliverables | Submit frontend and backend source code, a Postman Collection documenting every endpoint with request and response examples, an ERD created with an online diagram tool and exported as PDF, JPG, or PNG, and a README with run instructions. |

Reviewers assess CRUD functionality, PostgreSQL queries, readable modular code, complete and runnable Postman documentation, and ERD accuracy. The PDF specifies no scoring weights, submission deadline, deployment requirement, repository visibility, submission channel, or interface language.

## Approved project decisions

These choices define the MVP and its quality checks. They include details left open by the test.

| Area | Decision and rationale |
| --- | --- |
| Architecture | Keep frontend and backend in one Git repository on GitHub. Next.js calls a FastAPI REST API using JSON and JWT. The backend owns business rules and database access. |
| Frontend | Use TypeScript, Tailwind CSS, shadcn/ui, and Lucide React with Next.js. |
| Backend | Use Python, FastAPI, SQLAlchemy, and Alembic for migrations. Test and document endpoints with Postman. |
| Design | Use UI UX Pro Max in Part 02. Build an original, dark-first interface with a black background, clear hierarchy, simple navigation, and few buttons. Avoid decorative images, gradients, glassmorphism, and excessive animations. Support mobile layouts, readable contrast, labeled fields, and visible keyboard focus. |
| Quality | Show loading, empty, and error states. Validate inputs on the backend, avoid unnecessary queries and requests, and keep setup reproducible. |

### Authentication and access

- Seed demo users in PostgreSQL so login and assignee selection share the same accounts. Document demo access in the README.
- Authenticate with email and password. Store password hashes. Issue expiring JWTs and validate them on protected endpoints. Logout ends the local session.
- All users see the task list and basic details. Supervisors have full CRUD. Members may change status and contribute only to their assigned tasks. Only supervisors and the current assignee can access collaboration data.
- Keep secrets outside version control. Decide token storage and the detailed authentication flow during Part 02.

### Task rules

- Require all five task fields. Reject blank or whitespace-only titles and descriptions. Allow duplicate titles.
- Each task references exactly one existing user by ID. Display the user’s name and retrieve available users through the API.
- Default to Todo (`todo`). Allow transitions in either direction between any supported statuses, including In Progress (`in_progress`) and Done (`done`).
- Require a timezone-aware deadline. Display and edit in Asia/Jakarta. A supervisor must explain any deadline change.
- A task is overdue when its deadline precedes the current instant and its status is not Done. Derive this condition without storing another status.
- Confirm deletion before permanently removing a task.

## Optional project extension\n\nSupervisor review, evidence, task discussion, progress tracking and extension requests were approved after MVP integration. These are project enhancements, separate from the company chatbot bonus. The supervisor demo exercises the original CRUD acceptance criteria.\n\n## Scope boundaries

The MVP covers authentication, shared task CRUD, status updates, assignment, deadlines, persistence, and required documentation. Search, status or assignee filters, summaries, overdue indicators, sorting, and toast notifications are optional enhancements. Defer pagination, Kanban, and light mode.

Exclude registration, password recovery, email verification, OAuth, role management, multiple organizations or workspaces, invitations, real-time messaging, email notifications, calendar integration, payments, microservices, Kubernetes, and cloud deployment from the current scope.

## Optional company bonus

Pages 2–3 describe an LLM chatbot integrated through the backend. Answer questions using actual task data. Examples cover unfinished tasks, completed counts, deadlines today, and assignment by title. Select a provider in Part 09 if approved. Keep API keys on the backend and core features independent of AI availability.

If implemented, the README must explain how the chatbot works, which model and libraries it uses, and how to run it.

## Acceptance criteria

AC-01 through AC-27 verify the approved core scope, including internal quality decisions. AC-28 through AC-33 apply only if the bonus is implemented.

| ID | Scenario | Expected result |
| --- | --- | --- |
| AC-01 | Sign in with valid credentials | The user enters the application with a JWT session. |
| AC-02 | Enter an incorrect password | Login fails with a clear error message. |
| AC-03 | Request task data without a JWT | The API returns 401 Unauthorized. |
| AC-04 | Use an expired JWT | Access is denied and the user is prompted to sign in again. |
| AC-05 | Log out | The local session ends and the login screen appears. |
| AC-06 | Open the task list | All stored tasks appear regardless of assignee. |
| AC-07 | Open an empty task list | The interface displays a clear empty state. |
| AC-08 | Submit a valid new task | The task is saved and appears in the list. |
| AC-09 | Submit a blank or whitespace-only title | Validation explains the error and prevents creation. |
| AC-10 | Edit a task | PostgreSQL stores the updated values. |
| AC-11 | Change a task status | The selected status appears and persists. |
| AC-12 | Confirm task deletion | The task disappears from the list and database. |
| AC-13 | Cancel deletion | The task remains unchanged. |
| AC-14 | Refresh the browser | Saved changes remain visible. |
| AC-15 | Request a missing task | The API returns 404 Not Found. |
| AC-16 | Open the task form | The assignee dropdown displays users retrieved from the API. |
| AC-17 | Assign a user | The task displays the selected user's name. |
| AC-18 | Reassign a task | The stored relationship points to the newly selected user. |
| AC-19 | Submit a nonexistent assignee ID | The backend rejects the request without saving changes. |
| AC-20 | Sign in as another user | All tasks remain visible. |
| AC-21 | Restart frontend and backend | Previously stored tasks remain available in PostgreSQL. |
| AC-22 | Use the application on a mobile screen | Core controls remain usable without clipping. |
| AC-23 | Navigate forms by keyboard | Fields and buttons are reachable with visible focus. |
| AC-24 | Import the Postman Collection | Every endpoint can be tested using the documented examples. |
| AC-25 | Compare the ERD with the database | Tables, fields, and relationships match. |
| AC-26 | Follow the README from setup to startup | Both applications run using the documented instructions. |
| AC-27 | Inspect the repository | No private credentials or secrets are exposed. |
| AC-28 | Ask for unfinished tasks | The response lists exactly the tasks whose status is not Done. |
| AC-29 | Ask how many tasks are complete | The count matches the stored Done tasks. |
| AC-30 | Ask which tasks are due today | Results match today's date in Asia/Jakarta. |
| AC-31 | Ask for an assignee by title | The response identifies the assignee or requests clarification for ambiguous titles. |
| AC-32 | Make the AI service unavailable | Core task management remains usable. |
| AC-33 | Review chatbot documentation | The README covers operation, model, libraries, and setup. |
