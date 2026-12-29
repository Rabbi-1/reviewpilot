# ReviewPilot

ReviewPilot helps developers inspect changes in public GitHub pull requests.
The homepage offers an **offline demo**. **Analyze PR** is disabled and
pasted links stay in the browser. The [submission API](#submit-a-review)
can save a pending request. GitHub retrieval and AI analysis are [planned](ROADMAP.md).

## Try the demo

Start the [frontend alone](frontend/README.md#run-the-frontend) or the
[full stack](#run-locally). Open [ReviewPilot](http://127.0.0.1:3000) and
choose **Try a Demo**. The mock review of PR #42 shows how a change to
`src/cart.ts` allows a quantity of zero. Choose **Show suggested fix** to
see the correction. Close the review or press **Escape** to return focus
to **Try a Demo**. The URL field keeps your text.

Once the homepage loads, the example works offline. It uses local assets
and sample data, requires no sign-in or keys, and makes no requests to
GitHub or an AI provider.

## Run locally

Run these commands from the repository root with Docker Compose v2.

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

| Service | Default address | Purpose |
| --- | --- | --- |
| Next.js | [Homepage](http://127.0.0.1:3000) | Serves the demo and forwards `/api/v1` requests to FastAPI |
| FastAPI | [API docs](http://127.0.0.1:3000/api/v1/docs) via Next.js or port 8000 directly | Runs migrations, validates PR links and accepts guest reviews |
| PostgreSQL | `postgres:5432` inside Compose | Stores reviews and pending jobs |
| Redis | `redis:6379` inside Compose | Limits submission requests and will support background jobs |

Set `FRONTEND_PORT` or `API_PORT` in `.env` to change a published port.
Use `docker compose ps` to see the actual addresses. The images copy source
at build time. Repeat the startup command after edits. To rebuild just the
UI while the stack is running, use `docker compose up --build -d --wait --no-deps frontend`.
Stop the stack with `docker compose down` to retain both data volumes.

## Validate a pull request link

In the [API docs](http://127.0.0.1:3000/api/v1/docs), open
`POST /api/v1/pull-requests/validate` and choose **Try it out**. Send this JSON body.

```json
{"url":"https://github.com/Rabbi-1/reviewpilot/pull/9"}
```

A valid link returns HTTP 200 with the parsed identifiers.

```json
{"owner":"Rabbi-1","repository":"reviewpilot","pr_number":9}
```

Use the main PR link without a trailing slash, query, fragment or extra path
such as `/files`. The PR number must be a positive decimal integer without
leading zeros and fit in the database column (maximum 2,147,483,647).
Invalid links return HTTP 422.

This endpoint checks syntax only. It makes no GitHub requests, saves no data
and starts no review. Public access and PR existence will be checked during
retrieval. The homepage still keeps pasted links in the browser.

## Submit a review

With the stack running, send `POST http://127.0.0.1:3000/api/v1/reviews`
in Postman or use the [API docs](http://127.0.0.1:3000/api/v1/docs).
Choose a raw JSON body and keep cookies enabled.

```json
{"url":"https://github.com/Rabbi-1/reviewpilot/pull/10"}
```

On **201 Created**, PostgreSQL has saved a `reviews` row and its
`review_jobs` row in one transaction. The response includes `id`, `owner`,
`repository`, `pr_number`, `status`, `created_at` and `expires_at`.
`pending` means the job is saved. No worker dispatch, GitHub lookup or
AI analysis runs yet.

- **Read your review** with `GET /api/v1/reviews/{id}` using the path in
  the `Location` header. Keep the same host and `reviewpilot_guest` cookie.
  Only a hash of the random cookie is stored. Missing, inaccessible and
  expired reviews all return 404.
- **Retry** with the same cookie and PR link to get 200 and the original ID.
  Owner and repository matching ignores case. Wait for the first response
  before retrying. Requests without a guest cookie start independent sessions.
- **Limits** allow three pending reviews per guest and 60 valid submission
  attempts per minute per API peer, including retries. Requests through
  Next.js share the proxy's allowance. Exceeding either limit returns 429.
  Invalid links return 422. Storage or rate limiter failures return 503.
- **Expiry** blocks access after 24 hours. Later submissions remove expired
  rows for that guest. New sessions also remove up to 100 expired reviews
  and their jobs per submission.

## Verify the stack

[Health](http://127.0.0.1:3000/api/v1/health) checks the API process.
[Readiness](http://127.0.0.1:3000/api/v1/ready) runs a SQL query and a Redis
ping. Expect `{"postgres":"ok","redis":"ok"}` or HTTP 503 with the unavailable
store identified.

With all four services healthy, run the checks from the repository root.

```sh
docker compose exec -T api alembic current --check-heads
docker compose exec -T api alembic check
docker compose exec -T api ruff check
docker compose exec -T api ruff format --check
docker compose exec -T -e RUN_INTEGRATION_TESTS=1 api pytest
docker compose exec -T frontend npm run lint
docker compose run --rm -T --no-deps frontend npm run build
docker compose run --rm -T --build --no-deps e2e
```

The submission tests migrate a temporary PostgreSQL schema and remove it
afterward. The database user needs permission to create schemas.
The last command builds and runs a temporary Playwright container against
the running frontend. The first build downloads Chromium. The four regular
services start without it. You can also [run the tests with npm](frontend/README.md#browser-tests).

## Run the API separately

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
the migrations. It runs Ruff, pytest with PostgreSQL and Redis, ESLint, a
production build with TypeScript checks, and Playwright against the running
development frontend at desktop and phone sizes.

## Planned architecture

[![ReviewPilot system architecture. Next.js and FastAPI accept public PR links. Redis queues work for Celery, which reads GitHub, requests AI feedback and saves validated results in PostgreSQL.](docs/assets/architecture.svg)](docs/assets/architecture.svg)

1. **Submit a link.** FastAPI validates the URL, saves a review request in
   PostgreSQL and queues the job through Redis.
2. **Analyze the changes.** A Celery worker fetches the public diff for a
   specific revision, requests AI feedback and checks each finding against
   the changed lines.
3. **Inspect the report.** The Next.js interface shows the findings alongside
   the diff, with suggested fixes, test cases and a downloadable report.

The planned integration will read public data only. It will never run
pull request code or post comments.
