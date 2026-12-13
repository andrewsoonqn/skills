---
name: t3code-fork
description: Branching, rebasing, and integration workflow for the personal t3code fork. Use before graduating or undoing a feature, branching, rebasing, or committing inside the t3code fork checkout.
---

# Local T3 Code Fork Workflow

This checkout is a personal fork of `pingdotgg/t3code` (`upstream`) pushed to `andrewsoonqn/t3code` (`origin`).

## Branch rules

Keep `main` a fast-forward mirror of `upstream/main`. Reserve local `fork/<name>` branches for changes you want in Beta, one branch per feature. Use any other feature branch name for work in progress. Reserve `fork/live` for the last verified Beta (before Reload, not necessarily installed) and `fork/base` for stable features. Leave both unchecked out. Inspect the combined changes with `git diff upstream/main fork/live`. Start new features from `fork/base` when present. The staged updater merges upstream into it once, then rebases active features in private. Cache hits depend on the exact base and feature commits. A cached feature is still active.

An older Beta without the background updater needs one desktop upgrade before it can offer Reload. After that, no activation is needed.

Beta watches upstream `main` and the committed tips of local `fork/` branches. When they change, the updater combines them in a private checkout, builds Beta, and verifies it. The running app stays open until you click Reload. To check for changes and start the build immediately, run `"$HOME/dev/t3code-fork-update/update.sh" --prepare`.

Put new logic in isolated files and keep edits to existing upstream files to minimal wiring hooks.

## Graduate a feature only on explicit request

1. Verify the feature in Beta, its tests, and its dependencies. Graduate dependencies first. Check `git worktree list --porcelain` and status. Stop if the feature has uncommitted work, another session owns it, or the current candidate has not been verified. Record the feature and base SHAs.
2. In a clean detached worktree at the recorded base, merge the original feature tip with `git merge --no-ff -m "graduate(fork/<name>): <reason>" <feature-sha>`. Inspect the net diff and rerun feature checks. Keep the original history. The first-parent subject records stable membership.
3. Release the feature checkout only when authorized. Under the updater's `staged/updater.lock` (exclusive `fcntl.flock`), recheck both branches are unchecked out. Use one `git update-ref --stdin` transaction to create `refs/heads/graduated/<name>` at the original tip, update `refs/heads/fork/base` from the recorded base to the verified merge, and delete `refs/heads/fork/<name>` conditional on the recorded tip. Stop on any mismatch. Never discard the original tip.
4. Release the lock, run `--prepare`, and verify the exact candidate reaches `ready`, the feature is absent from active inputs, and its behavior survives. Leave Reload to Andrew.

To undo, check dependencies first. On a detached worktree at the current base, revert the graduation with `git revert --no-commit -m 1 <merge-sha>` and commit as `ungraduate(fork/<name>): <reason>`. Make a fresh active branch tip by reverting that reversal on top of the new base. Restoring only the archived tip would leave its commits already reachable from the base. Verify both trees, then atomically advance the base and create the active branch under the same lock. Rebuild and verify as above.

## Local UI iteration

From the fork checkout, run `npm run dev:desktop` for desktop UI changes or `npm run dev:web` for web-only changes. Keep the dev server running so Vite reloads edits without a DMG rebuild.
