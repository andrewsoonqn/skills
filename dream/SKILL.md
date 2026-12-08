---
name: dream
description: Periodic maintenance pass that audits recent sessions, deduplicates ~/.agents/memory/MEMORY.md, and flags stale memory bullets or skill notes for approval.
disable-model-invocation: true
---

# Dream (Periodic Memory and Config Prune)

Run a bounded maintenance pass (weekly or monthly) over `~/.agents/memory/` and `~/.agents/skills/` to prevent sediment. Never silently rewrite instructions: always present one reviewable diff and wait for approval.

## 1. Gather Recent Signal

1. Read `/Users/andrewsoon/.agents/memory/MEMORY.md` and every file under `/Users/andrewsoon/.agents/memory/topics/`.
2. Read `/Users/andrewsoon/.agents/AGENTS.md` and scan active skill descriptions under `/Users/andrewsoon/.agents/skills/*/SKILL.md`.
3. Use `cass` (`session-search` skill) over the last 7-30 days to spot:
   - Recurring corrections or tool quirks that appeared 2+ times and are not yet recorded.
   - Memory bullets or rules that were repeatedly violated (candidate for a deterministic script/linter instead of prose) or never relevant.

## 2. Propose Cleanup (Single Diff)

Group findings into four short lists with reference codes:
- **Add:** verified recurring quirks -> 1-line bullet in `MEMORY.md` (or a topic file) with `(YYYY-MM-DD, <session-id>)`.
- **Promote:** memory bullets that grew into a repeated multi-step workflow -> draft skill in `~/.agents/skills/.drafts/<name>/SKILL.md` (following `authoring-skills`).
- **Merge / Deduplicate:** overlapping bullets across `MEMORY.md`, topic files, `AGENTS.md`, or skills.
- **Prune:** stale, superseded, or one-off bullets (citing their provenance date/session), and task files older than 30 days under `~/.local/state/agent-tasks/` (`find ~/.local/state/agent-tasks -type f -mtime +30`).

## 3. Apply Only After Approval

Wait for Andrew's confirmation on which items to apply, then edit cleanly and commit atomically on `main`.

## Verify

- Every kept memory bullet has a `(YYYY-MM-DD, <source>)` tag.
- `MEMORY.md` stays under ~80 lines (multi-line detail lives in `topics/`).
- No silent edits occurred before approval.
