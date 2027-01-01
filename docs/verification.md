# Reviewer verification

## Scope and evidence

The mandatory test covers login, the shared task list, CRUD, status, API-backed assignment, PostgreSQL, JWT and documentation. Use the Project Manager for full CRUD. Roles, work review, evidence, discussion and the checklist are project extensions. The LLM assistant is the optional company bonus.

### Part 10 verification run

- A new working directory was populated from the current source including uncommitted changes, without dependency folders or real environment files. npm ci, ESLint, TypeScript and the production build passed. npm warned about the locked ESLint version. Next.js ignored an unrelated lockfile above the test directory.
- A fresh Python virtual environment passed pip check. A separate PostgreSQL 17 cluster used port 55441. The setup helper ran with the temporary port and a noninteractive synthetic password supplied in memory. Alembic upgrade, Alembic check, seed and 15 backend tests passed. This did not test a new Windows installation or the interactive password prompt.
- The Postman collection covers 24 OpenAPI operations with 33 saved requests and examples. Newman ran all 33 requests against the isolated API with local Ollama. All 33 assertions passed after fixing the runner's local binary path. The upload used the included ERD PNG. For a manual run select this file in Postman.
- Chrome used the production frontend on port 13010 and the API on 18010 with the matching temporary origin. The empty list, task creation, cancellation, refresh, persistence across restarting both services, deletion and redirect after logout were verified. Other evidence below includes earlier QA runs.
- The ERD was rendered with diagrams.net after adding the nullable position column. The source package excludes real credentials, the private test PDF, dependency folders, local runtime files and development tooling for coding assistants.

## Acceptance trace

| Criteria | Evidence and reproduction |
| --- | --- |
| AC-01–05 | Backend session tests verify login, wrong password, invalid and expired JWTs and logout. Newman checks access after logout. Chrome returns to login. |
| AC-06–08 | Start with the empty list. Create a task as Project Manager and open it as another user. Shared list behavior is covered by API tests and the browser walkthrough. |
| AC-09–12 | Whitespace title validation was checked in Chrome. Newman exercises create, read, deadline edit, status updates and deletion. Backend tests verify invalid input. |
| AC-13–15 | Cancel deletion and reload. Confirm the item remains. Confirm deletion and test retrieval of the missing ID for 404. |
| AC-16–20 | The API provides assignees. The collection selects Jessica. Tests cover reassignment, nonexistent user IDs, shared reads and denial of another member's private data. |
| AC-21 | Task data survived restarting the two application processes on the same database. |
| AC-22–23 | Desktop Chrome and Edge viewport checks covered mobile widths, task details, keyboard focus, Escape and reduced motion. Physical touch devices and a complete assistive technology audit remain untested. |
| AC-24–26 | Compare the [collection](Taskora.postman_collection.json), [ERD](taskora-erd.png) and [setup guide](../README.md) with the verification run above. Desktop Postman tested readiness. Newman ran the collection. |
| AC-27 | Review package contents, example environments and blank shared credentials. Pattern scanning reduces accidental exposure but is not a guarantee. |
| AC-28–33 | See [assistant QA](qa.md) for bilingual questions, failure handling, authorization and provider checks. The [AI guide](../README.md#ask-taskora) explains setup and limitations. |

## Limits of the review

This is a local development test. No production load test, penetration test, cloud deployment or external submission was performed. The assistant depends on a running local model. A cold start may require a retry. The desktop app's collection runner was not used for the end-to-end Postman run.
