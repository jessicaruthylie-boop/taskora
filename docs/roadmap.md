# Taskora — Development Roadmap

**Part 09 is awaiting review. Part 10 has not started.**

Follow [agent instructions](../AGENTS.md) and the [approved scope and acceptance criteria](context.md). Work on one part at a time. Verify results before checking off work, record important decisions, and obtain approval before advancing. Mandatory work takes priority.

Available statuses are Pending, In Progress, Awaiting Review, Completed, Skipped, and Blocked.

## Part 01 — Requirement Analysis & Project Planning

**Completed**

- [x] Inspect the workspace and confirm UI UX Pro Max is available.
- [x] Read all three pages of the technical test.
- [x] Separate mandatory, optional, and bonus requirements.
- [x] Identify functional and non-functional requirements.
- [x] Define scope, business rules, and acceptance criteria.
- [x] Evaluate the stack and plan all ten parts.
- [x] Obtain approval for the planning documents.
- [x] Create AGENTS.md, docs/context.md, and docs/roadmap.md.

## Part 02 — System & UI/UX Design

**Completed** · [Specification](design.md) · [Wireframes](wireframes.html)

- [x] Read and apply UI UX Pro Max.
- [x] Define visual identity, design tokens, and typography.
- [x] Map user flows and information architecture.
- [x] Create responsive wireframes and plan accessibility.
- [x] Design system architecture and authentication flow.
- [x] Design database relationships and prepare the [editable ERD](taskora.drawio).
- [x] Review the [ERD](taskora-erd.png) in diagrams.net.
- [x] Define the API contract.
- [x] Confirm Retro Ambient Minimalism — Vintage Warm and the [cursor interaction specification](design.md#global-cursor-reactive-ambient-ui). Implementation and testing belong to Part 06.
- [x] Finalize the approved design and complete the [architecture](architecture.md), [database](database.md) and [API](api.md) references after ERD review.

## Part 03 — Project Initialization

**Completed** · [Local setup](../README.md)

- [x] Check Node.js, npm, Python and Git.
- [x] Verify PostgreSQL 17.12 and pgAdmin 4 v9.19 on Windows. The postgresql-x64-17 service is running and pg_isready reports 127.0.0.1:5432 accepting connections. Authenticated application access will be tested in Part 04.
- [x] Define the repository structure and reuse the existing Git repository.
- [x] Initialize Next.js.
- [x] Prepare a Python virtual environment and initialize FastAPI.
- [x] Prepare environment templates and Git ignore rules.
- [x] Verify both applications start and the frontend forwards the health request.

## Part 04 — Database Development

**Completed** · [Setup](../README.md#local-database)

- [x] Prepare PostgreSQL and verify connectivity as taskora_app.
- [x] Implement SQLAlchemy models, relationships, and constraints.
- [x] Prepare Alembic migrations and inspect generated PostgreSQL SQL offline.
- [x] Apply migration 0001_users_tasks and run alembic check.
- [x] Seed demo users and verify that repeated runs preserve three accounts.
- [x] Verify queries and compare the schema with the ERD.

## Part 05 — Backend Development

**Completed** · [API](api.md) · [Postman Collection](Taskora.postman_collection.json)

- [x] Implement request and response schemas.
- [x] Implement password hashing, login, and JWT validation.
- [x] Provide the user list endpoint.
- [x] Implement task CRUD and status updates.
- [x] Validate input and handle errors.
- [x] Test endpoints and document examples in the Postman Collection. HTTPX replay covered all 11 routes. Verify Postman runner scripts during QA.

## Part 06 — Frontend Development

**Completed** · [Preview instructions](../README.md#frontend-preview)

- [x] Implement the design system and layouts.
- [x] Build login and task management screens with local demo data.
- [x] Build task forms and status and assignee dropdowns.
- [x] Implement deletion confirmation.
- [x] Handle loading, empty, and error states.
- [x] Check six viewport widths, keyboard controls, focus return and reduced motion in Edge. Repeat with live API data in QA.

## Part 07 — System Integration

**Completed**

- [x] Connect login, session handling, and logout.
- [x] Connect task CRUD and status updates.
- [x] Populate assignees from the API.
- [x] Handle API errors.
- [x] Verify persistence and end-to-end flows in Edge.

## Part 08 — Testing & Quality Assurance

**Awaiting Review** · [Verification results and limitations](qa.md)

- [x] Test authentication, CRUD, and API behavior.
- [x] Check database integrity and invalid input handling.
- [x] Test responsive layouts and keyboard access for task details, tab navigation and focus return.
- [ ] Review and refactor code.
- [x] Verify the Next.js production build.
- [ ] Check AC-01 through AC-27 and review mandatory documentation.

## Optional collaboration extension after mandatory QA

**Implemented** · The original technical test does not require this extension.

1. Add a constrained users.role and a separate supervisor demo account. Keep all tasks visible in the shared list. Require a supervisor for assignment, deadline changes, task creation and deletion. Allow members to update only their own assigned work. Verify identity and role from the authenticated database user on every write and attachment read.
2. Add task_events (task, actor, event type, payload, timestamp) in the same transaction as each change. Reuse events for discussion and progress notes. Resolve names and initial avatars from users. Preserve the role at event time. Do not invent historical actors.
3. Convert deadline dates to the end of their local day in Asia/Jakarta using Alembic and timestamptz. Add deadline_requests with proposed time, reason, decision and reviewer. Serialize decisions, reject stale requests and record old and new values. Derive overdue and upcoming labels from current time.
4. Add subtasks. Derive percentage from completed and total counts. Show an empty checklist when there are no subtasks. Notes capture completed work, current work and blockers.
5. Add evidence and reviews. Use bounded private PostgreSQL binary storage for small validated images and PDFs. Check ownership before preview or download. Separate upload from submission and keep task status independent of review status. Associate reviews with a submission version to prevent stale approvals.
6. Use /api/tasks/{id} subresources for activity, discussion, progress notes, subtasks, extension requests, evidence, submissions and reviews. Use ordinary HTTP. Keep the Aurora header and put Overview, Progress, Evidence, Discussion and Activity inside task details.
7. Test supervisor CRUD, assigned member access, unrelated member denial, deadlines, duplicate decisions, file validation and review transitions. Synchronize the ERD, DBML, API examples and Postman Collection with the implemented schema.

Verified with eight backend tests, 29 HTTP requests covering 23 operations and Edge checks on mobile and desktop. Postman desktop import remains unverified. Recheck the six-table ERD in an online diagram editor before final submission.

## Part 09 — AI Chatbot Integration (Optional Bonus)

**Awaiting Review** · [Assistant verification](qa.md) · [Setup](../README.md#ask-taskora)

- [x] Obtain approval for the bonus and local Ollama runtime.
- [x] Select Qwen2.5 1.5B and design the chatbot workflow.
- [x] Integrate the LLM through FastAPI and retrieve only relevant task data.
- [x] Implement the chat interface.
- [x] Verify answer accuracy and service failure handling.
- [x] Document the model, libraries, operation, and setup.
- [x] Verify AC-28 through AC-33.

## Part 10 — Final Documentation & Submission

**Pending**

- [ ] Finalize README.md and environment configuration examples.
- [ ] Finalize the Postman Collection and export the verified ERD.
- [ ] Test setup instructions from a clean environment where possible.
- [ ] Review repository contents and check for secrets.
- [ ] Verify all mandatory deliverables and any bonus documentation.
- [ ] Prepare the demonstration and interview notes.
- [ ] Complete the final submission review.

## Submission readiness

Confirm that core acceptance criteria pass, PostgreSQL data persists, every endpoint is testable in Postman, the ERD matches the database, and the README reproduces setup. Include both source trees and all required documentation. Verify the repository contains no private credentials. Include chatbot documentation if implemented.
