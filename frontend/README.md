# ReviewPilot frontend

The Next.js App Router serves a responsive homepage and an interactive mock
review. The demo uses local fonts, artwork and sample data. **Analyze PR** is
disabled while the public PR workflow is in development.

## Run the frontend

For the demo alone, use Node.js 22 and npm. From the repository root, run

```sh
cd frontend
npm ci
npm run dev
```

Open [ReviewPilot](http://127.0.0.1:3000) and choose **Try a Demo**.
The demo works without an API server or credentials. If Docker already
uses port 3000, use the running site or start Next.js on another port
with `npm run dev -- --port 3001`.

Use the [Compose setup](../README.md#run-locally) to run the API, PostgreSQL
and Redis too. With standalone Next.js, the API proxy defaults to
`http://127.0.0.1:8000`. Set `API_INTERNAL_URL` before starting Next.js if
FastAPI listens elsewhere.

## Browser tests

With the [Compose stack](../README.md#verify-the-stack) running, use this
command from the **repository root**. The test container shares the
frontend's network and uses its internal port 3000.

```sh
docker compose run --rm -T --build --no-deps e2e
```

Alternatively, after `npm ci`, run these commands in **frontend/** with
the app running. Set `PLAYWRIGHT_BASE_URL` if the site uses an address
other than `http://127.0.0.1:3000`.

```sh
npx playwright install --only-shell chromium
npm run test:e2e
```

[Playwright](tests/landing.spec.ts) checks the input underline, fingertip
alignment, keyboard and touch interactions, and focus when the demo closes.
It also checks that a pasted link stays local and reopens the same mock
review with the browser offline. Run `npm run lint` and `npm run build` for
lint and TypeScript checks.

## Where to edit

- [page.tsx](src/app/page.tsx) and [page.module.css](src/app/page.module.css) define the heading, PR field and illustration layout.
- [review-preview.tsx](src/app/review-preview.tsx) switches between the homepage and the demo while keeping the input mounted.
- [demo-review.tsx](src/app/demo-review.tsx) contains sample PR #42, the finding and the suggested fix.
- [next.config.ts](next.config.ts) forwards `/api/v1` requests to FastAPI.
