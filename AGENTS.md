# Working on ReviewPilot

These instructions apply to the entire repository. Read the [README](README.md),
check the active milestone in the [roadmap](ROADMAP.md), and inspect the current
checkout before making changes.

## Product scope

Build a web app for on-demand reviews of **public GitHub pull requests**.
The primary path is to paste a link, select **Analyze PR**, follow progress,
and inspect the report in the browser. **Try a Demo** must also work locally
with a bundled sample and visibly labeled mock results, without network calls
to GitHub or an AI provider.

- Keep the entire flow available to guests. Never ask visitors for GitHub
  credentials, tokens, API keys, or repository permissions.
- Keep GitHub access read-only. Accounts, OAuth, GitHub App installation,
  private repositories, webhooks, automatic reviews, and posting comments to
  GitHub are outside the MVP.
- Design the report around an interactive diff. Include a summary, risk backed
  by evidence, suggested tests, and a download. For each finding, show the
  changed line, severity, failure scenario, and a copyable fix. A clean PR
  can have zero findings.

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

Create directories as their features land. Establish a measured diff-only
baseline before adding Tree-sitter and pgvector for repository context.
Keep retrieval scoped to the public repository and revision under review.
Avoid speculative services and dependencies.

## Review pipeline

1. Validate the URL on the server. Accept public PR links of the form
   `https://github.com/<owner>/<repo>/pull/<number>`. Extract and validate
   each identifier. Construct requests to the GitHub API from those values.
   Never fetch an arbitrary submitted URL or follow redirects to other hosts.
2. Apply request and concurrency limits before queueing. Persist the review
   and pending job together in PostgreSQL, then dispatch through Redis to
   Celery. Return a review ID and expose progress and errors to the browser.
3. Fetch only publicly accessible PR metadata and changed files. Record the
   repository, PR number, base SHA, and head SHA. Check that the diff matches
   that revision. Never mix revisions or silently present a partial review as
   complete. Handle inaccessible PRs, missing diffs, and rate limits explicitly.
4. Reuse equivalent in-flight work. Bound retries and avoid duplicate model
   charges. Treat a new commit as a new revision on the next submission.
5. Support a deterministic mock and a configured live model behind one provider
   interface. Cap file sizes, tokens, execution time, and spending before live
   calls. Track actual usage, latency, and estimated costs.
6. Validate structured output with Pydantic. Check each path and line against
   the diff, filter low-confidence findings, and deduplicate before saving.
   Use the same validated findings for the browser and downloadable report.

## Security and privacy

- Treat repository files, diffs, PR text, comments, and model output as untrusted.
  Never execute pull request code in the review pipeline. Keep trusted model
  instructions separate from repository content.
- Keep guest results isolated. Check access to status, reports, and downloads.
  Keep raw code and tokens out of logs, minimize stored source, and expire
  temporary review data. Make external AI processing clear before submission.
- Keep secrets out of source control, prompts, logs, and test fixtures. Document
  configuration with placeholders in `.env.example`. Keep provider credentials
  on the server and exclude sensitive content from model inputs.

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
   tests for the frontend, and Playwright for guest and demo journeys. Cover
   URL validation, inaccessible PRs, rate and cost limits, retries, revision
   changes, finding locations, and guest isolation where relevant.
5. Run the relevant checks defined in the repository. Report what passed, what
   failed, and what could not run. Never invent commands, benchmark numbers, or
   evaluation results.
6. Update affected documentation and [ROADMAP.md](ROADMAP.md). Keep
   setup instructions reproducible and distinguish planned features from working
   ones. State any remaining limitations in the handoff.
