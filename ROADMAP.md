# ReviewPilot roadmap

**Up next** · Milestone 3 continues with guest review submission. Reuse the
URL validator and keep the offline demo independent.

**MVP goal** — A visitor can paste a public GitHub pull request URL, follow
the analysis, and inspect a report in the browser without signing in,
installing an app, or granting repository access.

## Project setup

- [x] Define the [guest review workflow](README.md) and [development conventions](AGENTS.md).
- [x] Map the [proposed system architecture](docs/assets/architecture.svg).

## 1. Run the local stack

- [x] Start Next.js, FastAPI, PostgreSQL, and Redis with Docker Compose from a fresh checkout.
- [x] Apply Alembic migrations to an empty database and verify API readiness against both data stores.
- [x] Document local setup and verification in the [README](README.md#run-locally).
- [x] Run linting and tests in [GitHub Actions](.github/workflows/ci.yml).

## 2. Try a sample review

- [x] Make **Try a Demo** load a bundled sample PR and a deterministic mock review.
- [x] Label the mock results clearly and verify the demo works offline without API keys.
- [x] Run [desktop and phone tests](frontend/tests/landing.spec.ts) in Docker for the layout, keyboard navigation and offline demo.

## 3. Review a public pull request on demand

- [x] [Validate GitHub PR links](README.md#validate-a-pull-request-link) in FastAPI and test valid and invalid inputs.
- [ ] Accept explicit review submissions through the form and API.
- [ ] Handle inaccessible PRs, missing diffs, and GitHub rate limits.
- [ ] Read the public diff without writing to GitHub and record the exact commits reviewed.
- [ ] Apply request and concurrency limits before queueing. Test that guests can access only their own reviews.
- [ ] Queue work through Redis and Celery, persist progress in PostgreSQL, and show failures in the UI.
- [ ] Test retries, duplicate submissions, and new commits arriving during a review.

## 4. Analyze the diff and deliver the report

- [ ] Enforce input size, time, token, and spending limits before enabling live AI calls.
- [ ] Connect a live AI provider alongside the mock. Explain what code is sent and record usage and latency.
- [ ] Validate and deduplicate model findings against changed lines. Test a clean PR with zero findings.
- [ ] Show a summary, risk assessment with evidence, and suggested tests.
- [ ] Link each finding to the interactive diff with severity, an explanation, and a copyable fix.
- [ ] Offer a downloadable report and verify the full guest flow in Playwright.

## 5. Measure the value of repository context

- [ ] Establish a diff-only baseline on labeled buggy and clean PRs.
- [ ] Retrieve relevant code from the same public repository revision using Tree-sitter and pgvector.
- [ ] Compare precision, recall, finding location accuracy, latency, and cost on the same examples.

## 6. Deploy and showcase

- [ ] Load-test the queue and API, verify recovery from provider failures, and document operational limits.
- [ ] Deploy the web app and verify both the demo and a public PR review from a fresh browser session.
- [ ] Check the architecture diagram against the deployed system and add setup instructions and measured results to the README.

## Outside the MVP

Accounts, GitHub OAuth, private repositories, GitHub App installation,
webhooks, and posting reviews back to GitHub are optional future work.
The public link workflow will remain available without an account.
