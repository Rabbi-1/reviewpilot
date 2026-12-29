# ReviewPilot

**Paste a public GitHub pull request link. Get an AI review of the lines that changed.**

ReviewPilot will show where a change could introduce a bug, how to reproduce it
and what to fix. You can explore the diff in your browser without signing in,
installing a GitHub App or granting repository access.

**Status** · The homepage and offline demo are available locally. Choose
**Try a Demo** to inspect a mock review of PR #42 and reveal a suggested fix.
**Analyze PR** is disabled. A pasted link stays in your browser.
[View the roadmap](ROADMAP.md).

## Run locally

Use Docker Compose v2 from the repository root. No GitHub or AI keys are needed.

On first setup, copy [.env.example](.env.example) to `.env` and fill in
`POSTGRES_PASSWORD` with a unique local password. Keep `.env` private.
Compose requires nonempty `POSTGRES_DB`, `POSTGRES_USER` and `POSTGRES_PASSWORD`.
If you have an existing database, use its current credentials. Editing `.env`
alone won't change the password stored in PostgreSQL.

Start the stack and check that all four services are healthy.

```sh
docker compose up --build -d --wait
docker compose ps
```

Open [ReviewPilot](http://127.0.0.1:3000) and check
[readiness](http://127.0.0.1:3000/api/v1/ready) through the frontend.
FastAPI returns `{"postgres":"ok","redis":"ok"}` when a SQL query and a Redis
ping succeed. If either fails, it returns HTTP 503 and names the unavailable store.

The API applies Alembic migrations before starting. By default, PostgreSQL
and Redis stay inside the Compose network. The frontend (3000) and API
(8000) bind to loopback. Change `FRONTEND_PORT` or `API_PORT` in `.env` if needed.

Verify the schema and run the backend tests against both services.

```sh
docker compose exec api alembic current --check-heads
docker compose exec api alembic check
docker compose exec -e RUN_INTEGRATION_TESTS=1 api pytest
```

Rebuild after source changes using the startup command above.
`docker compose down` stops the stack and keeps both data volumes.

For desktop and mobile checks, see the [frontend browser tests](frontend/README.md#browser-tests).

### Run the API separately

With Python 3.13 or newer and uv installed, run these commands from the repository root.
uv uses the versions in [backend/uv.lock](backend/uv.lock).

```sh
cd backend
uv run --locked uvicorn app.main:app --reload
```

Open [the health endpoint](http://127.0.0.1:8000/api/v1/health) to check for
`{"status":"ok"}`. This confirms the API can respond. It does not check
PostgreSQL or Redis.

If you publish PostgreSQL locally, set `POSTGRES_HOST` and `POSTGRES_PORT` in
`.env` to match the host binding. From `backend/`, use
`uv run --locked --env-file ../.env alembic current` to check that database.
The standalone API can load the same settings with `--env-file ../.env`
before `uvicorn`. Full readiness also requires a reachable Redis instance.

From `backend/`, run `uv run --locked pytest` for unit tests, `uv run --locked ruff check`
for linting and `uv run --locked ruff format --check` for formatting.

## Continuous integration

[GitHub Actions](.github/workflows/ci.yml) runs on pushes to any branch and
pull requests targeting `main`. Each run starts the Compose stack with a fresh
database, checks readiness through Next.js, and verifies the schema against
the migrations. It runs Ruff, pytest with PostgreSQL and Redis, ESLint, and
a production build that checks TypeScript.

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
posts comments. The bundled demo works without API keys or requests to
GitHub or an AI provider.
