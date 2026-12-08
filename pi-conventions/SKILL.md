---
name: pi-conventions
description: Conventions for standalone Pi sessions, Pi packages and extensions, herdr plugins, Pi Opener, pi-processes, and long-horizon recovery. Use when working in standalone Pi or editing Pi extensions.
---

# Pi Conventions

Conventions for standalone Pi sessions, Pi extensions, herdr plugins, and Pi tooling.

## Extensions and Packages

- When changing Pi extensions or herdr plugins, edit only user-owned source or configuration files. Never edit installed, generated, vendored, or update-managed files that upgrades will overwrite.
- After installing a Pi package, check whether it declares `pi.extensions`. If it does, assess whether it should load eagerly, after startup, or on demand, then ask whether to add the recommendation to `~/.pi/agent/lazy.json` and migrate it. Suggest this only after installation succeeds. Skip mentioning lazy loading if the package declares no extensions.

## File Paths and Opening Targets

- Write local file paths as bare text (relative to the working directory when possible, absolute when outside). Do not wrap local paths in Markdown links, because Pi Opener preserves existing links and cannot replace them with Herdr file-opening links.
- Open a file or website only when explicitly asked. "After done" means finish the requested work before opening it.
- "Show me" opens a file through Pi Opener in the reusable Neovim pane, or a website through Terminal Browser in the reusable browser pane.

## Session Resume Commands

Format a Pi session resume command as one copy-pasteable shell command:

```sh
cd <working-directory> && pi --session <session-id>
```

## Long-Running Commands (`@aliou/pi-processes`)

- For any command expected to take longer than 30 seconds, use the `process` tool from `@aliou/pi-processes` instead of blocking on `bash`. Check `process list` before starting a duplicate.
- Start with `process start`, a specific name, and `notify.onSuccess: "turn"` plus `notify.onFailure: "turn"` when completion needs action. Add log-match notifications for readiness when needed. Continue other work or end the turn, then inspect stdout/stderr with `process output` when notified.
- For conditional waits, launch a bounded read-only waiter via `process start` that sleeps between checks, prints one final result, and exits on match, error, or deadline. Identify local processes by PID plus start time. Stop obsolete waiters with `process stop`. Verify waiters survived after a Pi exit or reload instead of assuming they are still running.
- When asked to "babysit a process", launch a bounded polling loop via `process start` whose interval is adjustable through a control file without restarting. Start fast (30 seconds), switch to slow (5 minutes) once progress is stable, and return to fast on anomalies. Stop on completion, cancellation, or deadline, and report mode changes and interventions.

## Long-Horizon Recovery

- Identify the current session, working directory, and owning controller before acting. Inspect live state rather than assuming a saved transcript or settled turn means the controller exited. Reuse the existing owner instead of creating duplicate controllers.
- Inspect command output and exit status to distinguish sandbox limits from service failures and explicit denials. Do not bypass denials, broaden access, or fabricate caller context.
- Send one focused continuation only after confirming the target is available. Verify new model responses and completed tools before claiming recovery or completion. Keep recovery, root-cause repair, and task acceptance as separate claims.
