---
name: dream
description: Periodic maintenance pass that audits recent sessions and deduplicates or prunes stale rules in skills, AGENTS.md, and glossary.md for approval.
disable-model-invocation: true
---

# Dream (Periodic Config and Skill Prune)

Run a bounded maintenance pass (weekly or monthly) over `~/.agents/skills/`, `~/.agents/AGENTS.md`, and `~/.agents/glossary.md` to prevent prose sediment. Never silently rewrite instructions: always present one reviewable diff and wait for approval.

## 1. Gather Recent Signal

1. Read `~/.agents/AGENTS.md`, `~/.agents/glossary.md`, and scan active skill descriptions under `~/.agents/skills/*/SKILL.md`.
2. Use `cass` (`session-search` skill) over the last 7-30 days to spot:
   - Recurring corrections or workflows (2+ times) that cannot be enforced in code/lint/tests and belong in a skill.
   - Rules that were repeatedly violated despite prose (candidates to move into a deterministic linter, test, or script).
   - Skills or rules that never fired and are likely no-ops on current models.

## 2. Propose Cleanup (Single Diff)

Group findings into four short lists with reference codes:
- **Enforce in code:** rules that belong in a repo linter, type check, test, or skill script instead of prose.
- **Add or tune skill:** recurring non-code workflows or preferences -> draft or edit a skill (following `authoring-skills`).
- **Merge / Deduplicate:** overlapping rules across `AGENTS.md` and skills.
- **Prune:** stale, superseded, or no-op rules and unused terms in `glossary.md`.

## 3. Apply Only After Approval

Wait for the user's confirmation on which items to apply, then edit cleanly and commit atomically on `main`.

## Verify

- Code/lint/tests are preferred over new prose wherever deterministic enforcement is possible.
- `ruby ~/.agents/skills/authoring-skills/scripts/check-skills.rb` passes after any skill edits.
- No silent edits occurred before approval.
