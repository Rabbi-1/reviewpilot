# ReviewPilot

ReviewPilot is an AI code reviewer for GitHub pull requests. Its goal is to help
developers spot bugs before merging by showing what can go wrong, where it can
happen, and how to fix it.

**Status** — Early development. This repository contains the project guidelines
and Git conventions. There is no runnable application yet.

## First milestone

Run the Next.js dashboard, FastAPI service, PostgreSQL, and Redis locally with
Docker Compose. Verify that the API can reach both data stores and that
database migrations and automated tests pass.

## How a review will work

```mermaid
flowchart LR
    GH[GitHub App] -->|PR webhook| API[FastAPI]
    API -->|Record delivery and job| DB[(PostgreSQL)]
    DB -->|Pending jobs| D[Job dispatcher]
    D --> Q[(Redis)]
    Q --> W[Celery worker]
    W -->|Fetch diff| GH
    W <--> AI[Mock or configured AI provider]
    W -->|Save validated findings| DB
    W -->|Publish if enabled| GH
    UI[Next.js dashboard] -->|REST| API
```

The first review will run in **dry-run mode** with a local mock provider.
Developers will be able to inspect findings without paying for API access or
posting comments to GitHub.

Before publishing a review, the worker will verify that each finding points
to a changed line and that the pull request still has the same head commit.
Repeated webhook deliveries should produce only one review.

## Development workflow

Keep `main` ready to run. Use one short-lived branch per change and open a
pull request against `main`. Start from an up-to-date local `main` with a
clean working tree.

```bash
git switch main
git pull --ff-only origin main
git switch -c feat/github-webhook-validation
```

### Branches and commits

Name branches `<type>/<short-kebab-case-description>`. Use lowercase words
separated by hyphens. Use Conventional Commits for commits and PR titles.

```text
<type>(<optional-scope>): <imperative summary>
```

Choose a type for each change. Omit the parentheses when there is no scope.

| Change | Branch | Commit or PR title |
| --- | --- | --- |
| Feature | `feat/github-webhook-validation` | `feat(github): verify webhook signatures` |
| Bug fix | `fix/duplicate-reviews` | `fix(worker): skip duplicate deliveries` |
| Documentation | `docs/local-setup` | `docs: explain local setup` |
| Maintenance | `chore/repository-setup` | `chore(repo): add project guidelines and ignore rules` |

Use `test` for test-only changes, `refactor` for restructuring without behavior
changes, `perf` for performance improvements, `build` for tooling or dependency
changes, and `ci` for automation workflows.

### Pull requests

- Keep commits focused. Describe the problem, the change, and how you tested it.
- Call out database migrations, new environment variables, and changes to GitHub permissions.
- Run the relevant checks and resolve failures before merging.
- Prefer a squash merge using the PR title, then delete the merged branch.

See [AGENTS.md](AGENTS.md) for engineering standards and project constraints.
