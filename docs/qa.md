# Taskora QA review

See [Part 10 verification](verification.md) for the final clean setup and complete collection run. Earlier sections describe the versions tested at each stage.

Baseline `17aaec1` · 2026-12-31 · Windows

## Reproduction and results

1. Extract the tracked application into a new directory. Use Node 22.16, Python 3.14.3 and PostgreSQL 17. Run npm ci, lint, type checking and the Next.js production build. All passed.
2. Create a fresh Python environment, install requirements and run pip check. Initialize an isolated PostgreSQL cluster on port 55439. Adapt the local setup helper in memory for that port and temporary credentials. Run Alembic upgrade, migration checks, seed and backend tests. All eight tests passed. Existing runtimes were reused. This does not verify a fresh Windows installation or the interactive password prompt.
3. Open the six-table schema in diagrams.net. Compare the draw.io cell labels and edge endpoints with the migrated database. All 47 application column names and 10 foreign keys matched. Alembic metadata was excluded. This comparison does not check every constraint or type.
4. In Postman Desktop 11.94.0, use the Lightweight API Client to send GET /api/ready. The result was HTTP 200 with status ready. Without an account this client cannot run a collection.
5. Run the [collection](Taskora.postman_collection.json) in order via Newman with cookies enabled. Supply projectManagerPassword and demoPassword privately from the seeded Project Manager and Jessica accounts. Use JESSICA_PASSWORD for Jessica if configured, otherwise DEMO_PASSWORD. Set Upload to a local PNG. All 29 assertions passed, including the expected 401 after logout. The collection creates and removes a test task.

## Edge walkthrough

The Project Manager created and assigned a task. The member posted a comment, requested more time, completed a checklist item, recorded progress and uploaded a PNG. Upload left the review unsubmitted. Explicit submission moved it to pending review. The Project Manager approved the extension and work. After signing in again, the preview and activity entries retained the identities, timestamps, deadline change and review. Progress reached 100% while task status remained To do.

At 1280 × 800 the deadline icon and date occupied separate lines. At 375 × 812 the Activity tab wrapped onto a second row. Both remained visible. The 1024 × 800 evidence preview was readable with vertical scrolling.

## Part 08 follow-up

The follow-up used a new production build with the UI fixes and the same isolated database. Lint, TypeScript and the build completed. Next.js ignored a lockfile outside the project.

- Chrome kept the calendar and timestamp together at 320, 375, 800, 1024 and 1280 CSS pixels. All five tabs fit at 375, 414 and 800 pixels. At 320 pixels the tab strip scrolled 50 pixels to reveal Activity on focus.
- Enter opened task details, Tab reached Activity, Enter selected it and Escape restored focus to the task. Reduced motion was emulated and the tab transition duration was zero. Native validation blocked a whitespace-only title.
- Edge rejected an earlier proposed deadline and uploaded a JPEG. In Chrome the Project Manager rejected the extension, opened the JPEG preview and requested a revision. The member uploaded a PDF and submitted version 2. The Project Manager could read the expected sample text. The deadline stayed unchanged and the activity log included the rejection and resubmission.

## Remaining coverage

Desktop viewport emulation does not verify physical touch devices. A physical phone, non-Chromium engines and a full assistive technology audit remain untested. Complete the acceptance checklist and repository review before submission.

## Part 09 ? local assistant

Nine backend tests passed, including authenticated chat, validation, a simulated Ollama outage followed by task retrieval, duplicate titles and midnight boundaries in WIB. Lint, type checking and production build passed in the isolated frontend copy.

Live Qwen2.5 1.5B through Ollama 0.40.26 and FastAPI returned the expected results for AC-28 through AC-31 against a PostgreSQL transaction that was rolled back. A deletion request returned guidance. AC-32 was exercised by the outage test. The README documents operation, libraries, model and startup for AC-33.

Chrome showed the same completed count as the dashboard for a member at 375 px. The dialog had no horizontal or vertical overflow for the short answer. The desktop page fit 1280 px. Newman passed Project Manager login, Ask Taskora and logout (three assertions). The full collection was not rerun in this pass.

Advanced Part 09 checks covered Qwen with the original four questions in both languages, a synthetic assignment, role-specific Chrome prompts, session reset and task navigation. Tests include offline inference errors, duplicate task titles, read-only handling and restricted collaboration. Browser checks used 375 and 1060 CSS pixels.

The advanced verification run passed 15 backend tests, including Jakarta date boundaries and forged context. The live provider passed 11 checks in a rolled-back PostgreSQL transaction. Newman passed six assertions across login, completed count, Jessica's assignments, a follow-up on unfinished work, pending reviews and logout. The follow-up retained the same person ID. The complete collection was not replayed in this run. ESLint, TypeScript and the production build passed on a temporary frontend copy. Migration 0003 passed Alembic check. The updated six-table ERD was rendered with diagrams.net.
