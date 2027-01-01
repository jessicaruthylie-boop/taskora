# Taskora demo and interview notes

## Five-minute demonstration

| Time | Action | Point to explain |
| --- | --- | --- |
| 0:00–0:45 | Sign in as Project Manager. Show All tasks and the status filter. | Login issues an HttpOnly cookie. The API validates the JWT and loads the user. |
| 0:45–1:45 | Create “Review login” with a description, Jessica as assignee and a future deadline. Edit the description, change status, then reload. | The dropdown uses GET /api/users. PostgreSQL stores the assignee ID as a foreign key. |
| 1:45–2:15 | Open delete confirmation and cancel it. | Validation and confirmation protect against accidental changes. |
| 2:15–3:15 | Open the same task as Jessica in a private window. Add a checklist item, post a note and upload the ERD PNG. Submit the evidence. | The backend checks the authenticated role and current assignment. Upload and submission are separate actions. |
| 3:15–4:00 | Refresh as Project Manager, provide feedback and inspect Activity. | Review state is independent of Todo, In Progress and Done. |
| 4:00–4:40 | Ask “Who owns Review login?” and “Berapa jumlah task yang sudah selesai?” | The model classifies the request. SQLAlchemy computes results from authorized rows. Point to the result in All tasks. |
| 4:40–5:00 | Delete only the demonstration task and sign out. | The MVP remains usable if the model is offline. |

## Questions to prepare for

**Why a shared task list with restricted collaboration?** The test asks users to see all tasks. Restricting attachments and conversations to the Project Manager and current assignee preserves that list while protecting more sensitive work.

**What happens if a user changes an ID in a request?** The backend checks the current user, role and relationship to the task. Child records must belong to the requested task. Hiding a frontend button would not enforce this.

**What does 100% mean?** Checklist progress is completed items divided by all items. No checklist means unknown progress. Team completion is Done tasks divided by tasks in scope. Neither measure alone establishes work quality.

**Why use both JWT and PostgreSQL?** The signed token establishes session identity. Reading the current user and assignment lets the API apply current permissions. Logout clears the cookie. A copied token remains valid until expiry.

**How is the assistant constrained?** It has a fixed list of operations, validated output, authorized SQLAlchemy queries and deterministic calculations. Model-selected excerpts and recommendations are bounded. It cannot write task records. Names and complex filters can be misunderstood.

**What would you improve next?** Measure API latency with a realistic data volume, paginate large results, test real mobile devices and add deployment-specific file scanning and shared rate limits before public use.

## Before sharing

- Run the application once from the extracted package. Use a clean local database and locally generated credentials.
- Check that the ZIP contains both source trees, the ERD PNG, the Postman JSON and README.
- Share the source package through the required channel. Keep local secrets, demo recordings containing private data and the original company PDF out of the package.
- If sharing GitHub instead, check repository access and verify that the shared revision includes the final documentation and migrations.
