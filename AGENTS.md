# Working on ReviewPilot

Read [README.md](README.md), check the active milestone in [ROADMAP.md](ROADMAP.md)
and inspect the working tree before editing. Keep changes small and focused on
the requested functionality. This is a solo project.

## Product

- A guest pastes a public GitHub PR URL, follows progress and inspects an
  interactive diff. Include severity, evidence, copyable fixes, suggested
  tests, a summary and a JSON download. A clean PR can have zero findings.
- Keep the flow free of sign-in, installation and visitor credentials.
  GitHub access is read-only. Private repositories, webhooks and automatic
  comments are outside the MVP.
- **Try a Demo** uses a bundled example with a visible mock label. It must
  work without API keys or calls to GitHub or the AI provider.

## Architecture and safeguards

Follow the [architecture diagram](docs/assets/architecture.svg). Use Next.js
App Router, TypeScript and Tailwind for the UI. Keep FastAPI routes under
`/api/v1`. Share one Python codebase between the API and Celery workers.
Use Docker Compose locally, SQLAlchemy 2.0 and Alembic for PostgreSQL,
and Redis for job delivery.

1. Validate `https://github.com/<owner>/<repo>/pull/<number>` on the server.
   Construct GitHub API requests from the parsed identifiers. Never fetch
   arbitrary URLs or follow untrusted redirects.
2. Limit requests and concurrency. Save the review and pending job together
   before dispatch. Make retries idempotent and avoid duplicate AI charges.
3. Verify public access, base and head commits, and diff completeness.
   Reject missing or mixed revisions before sending code to a provider.
4. Treat code, PR text and model output as untrusted. Never execute PR code.
   Separate instructions from content. Keep secrets and code out of logs.
   Disclose external processing and keep provider keys on the server.
5. Bound input size, time, tokens and spending. Track usage and latency.
   Support a deterministic mock. Never disguise a live failure as a demo.
6. Validate structured findings with Pydantic, check added lines against the
   exact diff and deduplicate. Use the same saved findings for UI and export.
   Restrict reads to the guest session and expire stored review data.
7. Measure a diff-only baseline before adding repository retrieval with
   Tree-sitter and pgvector. Scope retrieval to the reviewed repository and revision.

## Development workflow

- Check `git status --short --branch` and preserve unrelated work. Use
  short-lived `<type>/<kebab-case-description>` branches from `main`, such
  as `feat/public-pr-input`. Use Conventional Commits with an optional scope,
  such as `feat(web): accept public PR links` or `docs: explain local setup`.
- Use typed interfaces. Add migrations with schema changes and keep lockfiles
  in sync. Test affected behavior and failures with pytest, frontend component
  tests and Playwright as applicable. Report what ran and any limitations.
- Explain important decisions briefly. Keep the README, roadmap and diagram
  accurate. Keep documentation in these existing files unless asked otherwise.
  Never present planned work, mocks or estimates as measured results.
