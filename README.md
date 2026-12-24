# ReviewPilot

**Paste a public GitHub pull request link. Get an AI review of the lines that changed.**

ReviewPilot will show where a change could introduce a bug, how to reproduce it
and what to fix. You can explore the diff in your browser without signing in,
installing a GitHub App or granting repository access.

**Status** · Design stage. The application is not yet runnable. [View the roadmap](ROADMAP.md).

## System architecture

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
