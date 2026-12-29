# ReviewPilot frontend

Read the [project guidance](../AGENTS.md) and [frontend setup](README.md).
Use the App Router, TypeScript, Tailwind and CSS modules. Keep fonts and
artwork local so the demo can run without an internet connection after load.

- Keep the PR input separate from the bundled sample. Preserve the visitor's
  text when the demo closes and return focus to **Try a Demo**.
- Keep the heading upright and the field underlined. Check the fingertip
  alignment at 320px and desktop widths after changing the layout or artwork.
- Run lint, a production build and the [browser tests](README.md#browser-tests)
  for UI changes. When enabling live intake, test it separately and keep the
  demo checks that block API and external requests.

<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

<!-- BEGIN:nextjs-agent-upgrade -->

## Next.js upgrade reminders

Upgrade reminders emitted by this project's installed Next.js CLI during `next dev` or `next build` are part of the `experimental.agentUpgrade` workflow. Follow these reminders' instructions while respecting user instructions declining upgrades.

<!-- END:nextjs-agent-upgrade -->
