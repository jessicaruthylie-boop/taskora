# Taskora — Agent Instructions

Taskora is a simple task management web application for the PT Moonlay Technologies Developer Intern technical test.

## Before starting

- Read this file, [project context](docs/context.md), and [roadmap](docs/roadmap.md).
- Check the current part and the latest developer approval. A completed part does not authorize the next one.
- Consult the original technical test PDF when verifying company requirements. Keep company requirements, project decisions, optional enhancements, and bonus work separate.

## Collaboration

- Communicate with the developer in Indonesian. Use English for code, identifiers, comments, and project documentation.
- Explain each step and its technical rationale in beginner-friendly language so the developer can discuss it in an interview.
- Work on one part at a time. Prioritize mandatory requirements and avoid unnecessary complexity.
- Obtain explicit approval before starting another part, installing dependencies, changing system configuration, or deleting files.
- Preserve existing user changes. Keep roadmap progress consistent with verified work.
- After each task, report completed work, technical decisions, every file created or modified, any approved deletions, verification results, limitations, and current roadmap status.

## Engineering

- Use Next.js, TypeScript, Tailwind CSS, shadcn/ui, and Lucide React for the frontend.
- Use Python, FastAPI, SQLAlchemy, Alembic, PostgreSQL, and JWT for the backend and persistence. Use Postman, Git, and GitHub for testing, documentation, and version control.
- Keep code modular and readable. Use meaningful names and consistent conventions. Follow the approved API contract and database design.
- Enforce business rules and validate external input on the backend. Maintain database integrity.
- Hash passwords and validate JWTs on the backend. Keep secrets in environment variables. Never commit private credentials or expose LLM keys to the frontend.
- Verify functionality before marking work complete. Maintain the Postman Collection alongside API changes, keep the ERD consistent with the database, and provide reproducible setup instructions. Document the chatbot if implemented.

## Design

During Part 02, read and apply [UI UX Pro Max](.agents/skills/ui-ux-pro-max/SKILL.md).
Use an original, professional, dark-first interface with a black background, simple navigation, clear hierarchy, and few buttons. Prioritize usability, accessibility, and responsive layouts. Avoid decorative images, gradients, glassmorphism, and excessive animation.
