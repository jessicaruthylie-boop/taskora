# Taskora QA review

Baseline `17aaec1` · 2026-12-31 · Windows

## Reproduction and results

1. Extract the tracked application into a new directory. Use Node 22.16, Python 3.14.3 and PostgreSQL 17. Run npm ci, lint, type checking and the Next.js production build. All passed.
2. Create a fresh Python environment, install requirements and run pip check. Initialize an isolated PostgreSQL cluster on port 55439. Adapt the local setup helper in memory for that port and temporary credentials. Run Alembic upgrade, migration checks, seed and backend tests. All eight tests passed. Existing runtimes were reused. This does not verify a fresh Windows installation or the interactive password prompt.
3. Open the six-table schema in diagrams.net. Compare the draw.io cell labels and edge endpoints with the migrated database. All 47 application column names and 10 foreign keys matched. Alembic metadata was excluded. This comparison does not check every constraint or type.
4. In Postman Desktop 11.94.0, use the Lightweight API Client to send GET /api/ready. The result was HTTP 200 with status ready. Without an account this client cannot run a collection.
5. Run the [collection](Taskora.postman_collection.json) in order via Newman with cookies enabled. Supply supervisorPassword and demoPassword privately from the seeded supervisor and Ayu accounts. Use AYU_PASSWORD for Ayu if configured, otherwise DEMO_PASSWORD. Set Upload to a local PNG. All 29 assertions passed, including the expected 401 after logout. The collection creates and removes a test task.

## Edge walkthrough

The supervisor created and assigned a task. The member posted a comment, requested more time, completed a checklist item, recorded progress and uploaded a PNG. Upload left the review unsubmitted. Explicit submission moved it to pending review. The supervisor approved the extension and work. After signing in again, the preview and activity entries retained the identities, timestamps, deadline change and review. Progress reached 100% while task status remained To do.

At 1280 × 800 the deadline icon and date occupied separate lines. At 375 × 812 the Activity tab wrapped onto a second row. Both remained visible. The 1024 × 800 evidence preview was readable with vertical scrolling.

## Remaining coverage

Repeat keyboard-only navigation, reduced motion, rejection and revision flows, JPEG and PDF previews and validation errors in the live UI. Check other browsers and physical mobile devices. Complete the acceptance checklist and repository review before submission.
