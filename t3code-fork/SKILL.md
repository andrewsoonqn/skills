---
name: t3code-fork
description: Branching, rebasing, and integration workflow for the personal t3code fork. Use before branching, rebasing, or committing inside the t3code fork checkout.
---

# Local T3 Code Fork Workflow

This checkout is a personal fork of `pingdotgg/t3code` (`upstream`) pushed to `andrewsoonqn/t3code` (`origin`).

## Branch rules

- `main`: Pure fast-forward mirror of `upstream/main`. Never commit custom changes directly to `main`.
- Feature branches: One small branch per logical feature off `main` (for example `fix/acp-devin-skill-menu`, `pi-extension-bridge`, `feat/routing-presets`).
- Code layout: Put new logic in new isolated files and keep edits to existing upstream files to minimal wiring hooks.
- Integration branch: Combine active feature branches on a single integration branch (for example `fork/live`) for the local build you run.

## Updating from upstream

1. Fetch `upstream` and fast-forward `main` to `upstream/main`.
2. Rebase each active feature branch onto `main` (or restack with `git rebase --update-refs`).
3. Rebuild `fork/live` from the rebased feature branches.
4. Drop any feature branch once upstream ships an equivalent fix.

## Local UI iteration

From the fork checkout, run `npm run dev:desktop` for desktop UI changes or `npm run dev:web` for web-only changes. Keep the dev server running so Vite reloads edits without a DMG rebuild.

Once the UI is ready to install, run `/Users/andrewsoon/dev/t3code-fork-update/update.sh --local --restart` to build the local fork and restart `T3 Code (Beta).app`.
