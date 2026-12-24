# Working on ReviewPilot

These instructions apply to the entire repository. Read the [README](README.md)
and inspect the current checkout before making changes. Check `ROADMAP.md` for
the active milestone once it exists.

## Product goals

ReviewPilot will review GitHub pull requests and explain actionable bugs on
changed lines. Favor a few well-supported findings. A clean pull request can
have zero findings. Each finding should explain the failure, show the evidence,
and suggest a fix.

Build in small, verifiable increments. Start with the local development stack,
then GitHub integration, a dry-run review pipeline, and the review dashboard.
Add repository-aware retrieval after establishing a measurable diff-only baseline.

## Planned architecture

Use a modular monolith with independently running workers. Keep API handlers
thin and share application logic between the API and workers.

| Area | Responsibility |
| --- | --- |
| `backend/` | Python, FastAPI routes under `/api/v1`, Pydantic contracts, SQLAlchemy 2.0, Alembic migrations, and Celery workers |
| `frontend/` | Next.js App Router, TypeScript, Tailwind CSS, shadcn/ui, and TanStack Query for server state |
| Local services | Docker Compose, PostgreSQL for durable state, and Redis for queuing and caching |
| `evaluation/` | Labeled examples of buggy and clean pull requests, reproducible evaluation scripts, and measured results |
| `docs/` | Architecture decisions, Mermaid diagrams, API contracts, and operational guidance |

Create directories as their features land. Add pgvector and Tree-sitter when
implementing repository indexing. Avoid speculative services and dependencies.

## Review pipeline

- Verify GitHub signatures against the raw request body before accepting events.
  Enforce a unique delivery ID in PostgreSQL. Persist the event and pending job
  in one transaction so a queue outage cannot lose an accepted review.
- Make retries safe. Associate each review with its repository, pull request,
  and head SHA. Supersede outdated work and recheck the head before publishing.
  Prevent duplicate reviews and comments across retries.
- Keep model calls behind a provider interface. Support a deterministic local
  mock and dry-run mode without paid credentials. Label mock output clearly.
- Validate model output with Pydantic. Check paths and line numbers against
  the actual diff, deduplicate findings, and apply confidence and cost limits.
  Keep publishing separate from model generation.

## Security and privacy

- Treat repository files, diffs, PR text, comments, and model output as untrusted.
  Never execute pull request code in the review pipeline. Keep trusted model
  instructions separate from repository content.
- Verify workspace and repository access for every protected operation, including
  background jobs and retrieval. Use least-privilege GitHub App permissions and
  short-lived installation tokens.
- Keep secrets out of source control, prompts, logs, and test fixtures. Document
  configuration with placeholders in `.env.example`. Send private code to an
  external model only with explicit authorization and configuration.

## Making a change

1. Check `git status --short --branch` and preserve unrelated work. Follow the
   [development workflow](README.md#development-workflow). Use a short-lived
   `<type>/<description>` branch off `main` and Conventional Commits.
2. Identify the behavior to verify. Explain significant design decisions and
   trade-offs in plain language. Keep changes scoped to the requested milestone.
3. Use typed interfaces and explicit validation at service boundaries. Add an
   Alembic migration for schema changes. Commit dependency lockfiles with the
   corresponding manifest changes.
4. Test changed behavior and failure cases. Use pytest for the backend, component
   tests for the frontend, and Playwright for key user journeys. For webhook and
   worker changes, cover duplicates, retries, stale commits, and isolation.
5. Run the relevant checks defined in the repository. Report what passed, what
   failed, and what could not run. Never invent commands, benchmark numbers, or
   evaluation results.
6. Update affected documentation and the progress tracker when present. Keep
   setup instructions reproducible and distinguish planned features from working
   ones. State any remaining limitations in the handoff.
