# ReviewPilot

**Paste a PR. Get an AI code review.**

ReviewPilot will turn a public GitHub pull request link into an interactive
code review in your browser. Anyone will be able to use it without signing
in, installing an app, or granting access to a repository.

**Status** — Planning and repository setup. There is no runnable app yet.
The [roadmap](ROADMAP.md) tracks what we will build and how we'll verify it.

## How it will work

1. **Paste a link.** Enter a URL like `https://github.com/owner/repo/pull/42`
   and select **Analyze PR**. To explore a sample, choose **Try a Demo**.
2. **Follow the analysis.** Watch ReviewPilot fetch the changed files,
   analyze the diff, and check each finding against the code.
3. **Inspect the report.** Read the summary, see which changes carry risk
   and why, and jump to the relevant lines in the interactive diff. Each
   finding includes a severity, an explanation, and a fix you can copy.
4. **Take the results with you.** Review the suggested tests and download
   the report. ReviewPilot won't post comments or modify the repository.

The first version will review **public pull requests on demand**. Each report
will identify the commits it covers. If the author pushes new changes, submit
the link again to review the updated diff.

## Planned architecture

The browser submits the link and checks progress while a background worker
handles the review. The worker only reads public data from GitHub.

```mermaid
sequenceDiagram
    participant UI as Next.js
    participant API as FastAPI
    participant W as Celery worker
    participant GH as GitHub
    participant AI as AI provider
    UI->>API: Submit public PR link
    API->>API: Validate link and check usage limits
    Note over API,W: Save the job in PostgreSQL and queue it via Redis
    API-->>UI: Return review ID
    par Analyze the pull request
        W->>GH: Read public PR and changed files
        GH-->>W: Commit IDs and diff
        W->>AI: Request a review within budget
        AI-->>W: Return proposed findings
        W->>W: Validate findings and save report in PostgreSQL
    and Show progress
        UI->>API: Check review status
        API-->>UI: Return current progress
    end
    UI->>API: Fetch completed review
    API-->>UI: Return report
```

**Try a Demo** will use a bundled pull request and a clearly labeled mock
review. It will run locally without API keys or calls to GitHub or an AI
provider. We'll measure review quality on diffs before adding retrieval of
related code from the repository.

## Development workflow

Keep `main` ready to run. Use one short-lived branch per change and open a
pull request against `main`. Start from an up-to-date local `main` with a
clean working tree.

```bash
git switch main
git pull --ff-only origin main
git switch -c feat/public-pr-input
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
| Feature | `feat/public-pr-input` | `feat(web): accept public pull request links` |
| Bug fix | `fix/duplicate-reviews` | `fix(worker): reuse pending reviews on retry` |
| Documentation | `docs/local-setup` | `docs: explain local setup` |
| Maintenance | `chore/repository-setup` | `chore(repo): add project guidelines and ignore rules` |

Use `test` for test-only changes, `refactor` for restructuring without behavior
changes, `perf` for performance improvements, `build` for tooling or dependency
changes, and `ci` for automation workflows.

### Pull requests

- Keep commits focused. Describe the problem, the change, and how you tested it.
- Call out migrations, new environment variables, and changes to data handling or AI costs.
- Run the relevant checks and resolve failures before merging.
- Prefer a squash merge using the PR title, then delete the merged branch.

See [AGENTS.md](AGENTS.md) for engineering standards and project constraints.
