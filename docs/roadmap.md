# Taskora — Development Roadmap

**Part 06 is complete in local demo mode. Part 07 requires explicit approval.**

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

**Pending**

- [ ] Connect login, session handling, and logout.
- [ ] Connect task CRUD and status updates.
- [ ] Populate assignees from the API.
- [ ] Handle API errors.
- [ ] Verify persistence and end-to-end flows.

## Part 08 — Testing & Quality Assurance

**Pending**

- [ ] Test authentication, CRUD, and API behavior.
- [ ] Check database integrity and invalid input handling.
- [ ] Test responsive layouts and keyboard access.
- [ ] Review and refactor code.
- [ ] Verify production builds.
- [ ] Check AC-01 through AC-27 and review mandatory documentation.

## Part 09 — AI Chatbot Integration (Optional Bonus)

**Pending**

- [ ] Obtain a decision to implement or skip the bonus after core verification.
- [ ] Select an LLM provider and design the chatbot workflow.
- [ ] Integrate the LLM through FastAPI and retrieve only relevant task data.
- [ ] Implement the chat interface.
- [ ] Verify answer accuracy and service failure handling.
- [ ] Document the model, libraries, operation, and setup.
- [ ] Verify AC-28 through AC-33.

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
