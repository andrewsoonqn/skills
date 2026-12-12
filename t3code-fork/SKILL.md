---
name: t3code-fork
description: Branching, rebasing, and integration workflow for the personal t3code fork. Use before branching, rebasing, or committing inside the t3code fork checkout.
---

# Local T3 Code Fork Workflow

This checkout is a personal fork of `pingdotgg/t3code` (`upstream`) pushed to `andrewsoonqn/t3code` (`origin`).

## Branch rules

Keep `main` a fast-forward mirror of `upstream/main`. Reserve local `fork/<name>` branches for changes you want in Beta, one branch per feature. Use any other feature branch name for work in progress. Leave `fork/live` to the updater.

An older Beta without the background updater needs one desktop upgrade before it can offer Reload. After that, no activation is needed.

Beta watches upstream `main` and the committed tips of local `fork/` branches. When they change, the updater combines them in a private checkout, builds Beta, and verifies it. The running app stays open until you click Reload. To check for changes and start the build immediately, run `"$HOME/dev/t3code-fork-update/update.sh" --prepare`.

Put new logic in isolated files and keep edits to existing upstream files to minimal wiring hooks.

## Local UI iteration

From the fork checkout, run `npm run dev:desktop` for desktop UI changes or `npm run dev:web` for web-only changes. Keep the dev server running so Vite reloads edits without a DMG rebuild.
