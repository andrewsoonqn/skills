---
name: start-build
description: Auto-use when a NEW BUILD starts (a new feature, app, or substantial change) from a rough ask. Infer a TASK.md, ask only still-open decisions, then build. Stay quiet for one-sentence diffs, typo fixes, chores, or explicit lightning-fast builds of a settled spec.
---

# Start build

When the user starts a new BUILD with a rough ask, do not wait for them to remember a template, and do not start a spec-driven pipeline by default. Infer first, ask only what only they can decide, write a `TASK.md`, then build.

Stay quiet for one-sentence fixes, typo-level work, chores, and explicit `lightning-fast` builds of a settled spec. If they just want you to go, go.

## When to skip, and when to prototype first

- If you can describe the change in one sentence, skip `TASK.md`. State the intent in a few lines and start building, with a way to verify the result.
- If they are unsure what "done" looks like, or are clearly exploring, offer a throwaway prototype or spike first. If they want it, build something disposable, then write the `TASK.md` from what it taught.
- If at any point they just want you to go, go. Do not force a `TASK.md` over a clear "just build it."

## Required TASK.md contents (guidelines checklist)

Every `TASK.md` must have these sections, in this order:

1. **Interpreted task**: The agent's one-line read of the ask, which the user confirms.
2. **Goal + references**: What is being built, for whom, and why, plus links, screenshots, or examples.
3. **Done when**: Pass/fail checks, each with a way to verify it (a command, a test, or a user-visible check when a build alone cannot prove the claim).
4. **Out of scope**: What this pass will not include.
5. **Rules / constraints**: Stack, product rules, and things the agent must not decide for the user.
6. **Open questions**: Questions and answers recorded in this file so later sessions see them.

Optional sections, only when they apply:

7. **Steps**: Only when the user asks (for example, when a hard gate is needed before a long run). Do not add by default; the agent's task/todo list already shows progress.
8. **Decisions**: Only for task-specific direction changes. Lasting rules live in `AGENTS.md`, not here.

## Procedure

### 1. Infer first

Read the ask, the repo, and nearby context (`AGENTS.md`, `CLAUDE.md`, tests, existing APIs, and `TASK.md` if one exists). Fill every required section you can support from those sources. Prefer the repo over guesses.

Write the **Interpreted task** as one line, and confirm it before (or as) you write the rest. Do not ask about facts you can look up or restate what is already in the ask.

If the remaining gaps are unimportant, or the change is a one-sentence diff, skip the questions and the file, state the intent in a few lines, and start building.

### 2. Ask only what only they can decide

If something important is still underspecified and only the user can decide it (taste, product rules, tradeoffs, scope, what "done" means), ask.

Rules for questions:
- Use **open-ended questions** when the space is unbounded or intent/taste-driven (scope, done criteria, product rules) so you do not bias them toward your guesses.
- Use **numbered options** only when the choices are finite, discrete, or visual/concrete (such as picking between concrete tradeoffs or UI variants).
- Ask at most three or four questions at a time, most important first.
- Stop as soon as you can write a `TASK.md` that is good enough to build from. Do not grill to completion.
- Record the questions and answers in `Open questions` in `TASK.md`, not only in chat.

### 3. Write TASK.md, then build

Write `TASK.md` at the repo root of the current branch or worktree:

```md
# TASK: <name>

## Interpreted task
One-line read of the ask, confirmed by the user.

## Goal
What it should do and for whom, plus references (links, screenshots, examples).

## Done when
- [ ] pass/fail check, with a concrete way to verify it

## Out of scope
- things not to build this time

## Rules / constraints
- stack, product rules, things the agent must not decide for you

## Open questions
- questions and answers kept here for future sessions

## Steps
(optional; only when the user asks)

## Decisions
(optional; task-specific direction changes only. Lasting rules go in AGENTS.md.)
- YYYY-MM-DD: what changed and why
```

Omit `Steps` and `Decisions` unless they apply. Build against `TASK.md`, and verify every `Done when` item using its stated check before calling the work done.

## One TASK.md per branch or worktree

Keep one `TASK.md` per branch or worktree with no task IDs (the branch name is the ID). `TASK.md` is globally gitignored (`~/.gitignore_global`) and deleted before merging.

## Related skills

- If you are about to ask another agent something, use `ask-another-agent`.
- If a correction or repeated workflow should become a skill, use `matt-writing-for-agents`.
