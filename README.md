# ReviewPilot

**Paste a public GitHub pull request link. Get an AI review of the lines that changed.**

ReviewPilot will show where a change could introduce a bug, how to reproduce it
and what to fix. You can explore the diff in your browser without signing in,
installing a GitHub App or granting repository access.

**Status** · The homepage and API health endpoint run locally. PR analysis and
the demo are still planned. [View the roadmap](ROADMAP.md).

## Run the API

With Python 3.13 or newer and uv installed, run these commands from the repository root.
uv uses the versions in [backend/uv.lock](backend/uv.lock).

```sh
cd backend
uv run --locked uvicorn app.main:app --reload
```

Open [the health endpoint](http://127.0.0.1:8000/api/v1/health) to check for
`{"status":"ok"}`. This confirms the API can respond. It does not check
PostgreSQL or Redis.

From `backend/`, run `uv run --locked pytest` for tests, `uv run --locked ruff check`
for linting and `uv run --locked ruff format --check` for formatting.

## Planned architecture

[![ReviewPilot system architecture. Next.js and FastAPI accept public PR links. Redis queues work for Celery, which reads GitHub, requests AI feedback and saves validated results in PostgreSQL.](docs/assets/architecture.svg)](docs/assets/architecture.svg)

1. **Submit a link.** FastAPI validates the URL, saves a review request in
   PostgreSQL and queues the job through Redis.
2. **Analyze the changes.** A Celery worker fetches the public diff for a
   specific revision, requests AI feedback and checks each finding against
   the changed lines.
3. **Inspect the report.** The Next.js interface shows the findings alongside
   the diff, with suggested fixes, test cases and a downloadable report.

GitHub access is read-only. The worker never runs pull request code or
posts comments. A bundled demo will let visitors explore a sample review
without API keys.
