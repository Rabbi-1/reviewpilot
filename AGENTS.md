# Working on ReviewPilot

Read [README.md](README.md) and check [ROADMAP.md](ROADMAP.md) for the active
milestone. Verify the checkout with `git rev-parse --show-toplevel` and inspect
`git status --short --branch` before editing. For frontend work, also read
[frontend/AGENTS.md](frontend/AGENTS.md). Keep changes small and focused.

## Product

- **Current behavior.** The homepage offers a local mock review. Keep
  **Analyze PR** disabled until live intake is ready. Typing, pressing Enter
  or opening the demo must not transmit a pasted URL in the current release.
- **Try a Demo** uses a bundled example with a visible mock label. It must
  work after the page loads without API keys, a backend request, GitHub or
  an AI provider. Keep this path independent when adding live reviews.
- **Target workflow.** A guest pastes a public GitHub PR URL, follows
  progress and inspects an interactive diff. Include severity, evidence,
  copyable fixes, suggested tests, a summary and a JSON download. A clean
  PR can have zero findings.
- Keep the flow free of sign-in, installation and visitor credentials.
  GitHub access is read-only. Private repositories, webhooks and automatic
  comments are outside the MVP.

## Architecture and safeguards

The [Compose stack](compose.yaml) runs Next.js, FastAPI, PostgreSQL and
Redis. Keep FastAPI routes under `/api/v1`, which Next.js forwards to the API.
Use SQLAlchemy 2.0 and include Alembic migrations with schema changes.
The [architecture diagram](docs/assets/architecture.svg) shows the target
system. When adding Celery workers, share the API's Python codebase and use
Redis for delivery.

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

- Preserve unrelated work. Use short-lived `<type>/<kebab-case-description>`
  branches from an up-to-date `main`, such as `feat/public-pr-input`.
  Use Conventional Commits with an optional scope, such as
  `feat(web): accept public PR links` or `docs: explain local setup`.
- Commit when asked. Push or open a pull request only with explicit approval.
  Keep `HANDOFF.md`, `.env` and `compose.override.yaml` local.
- Use typed interfaces and keep `frontend/package-lock.json` and
  `backend/uv.lock` in sync with dependency changes.
- Test affected behavior and failures with pytest, frontend component tests
  and Playwright as applicable. Run the relevant [local checks](README.md#verify-the-stack).
  Rebuild after edits because the containers copy source at build time.
  Preserve local database volumes. Report what ran and any limitations.
- Explain important decisions briefly. Keep the README, roadmap and diagram
  accurate. Keep documentation in these existing files unless asked otherwise.
  Never present planned work, mocks or estimates as measured results.
