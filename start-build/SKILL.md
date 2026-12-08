---
name: start-build
description: Start a new build (feature, app, or substantial change) from a rough ask using TASK.md. Skip for one-sentence diffs, typo fixes, chores, or lightning-fast builds of a settled spec.
---

# Start build

When the user starts a new BUILD with a rough ask, do not wait for them to remember a template, and do not start a spec-driven pipeline by default. Infer first, ask only what only they can decide, write a session task file, then build.

**Audience:** The task file is an agent-facing scratchpad for you, later sessions, and subagents—assume the user will **not** read it. Always surface the **Interpreted task**, open questions, and end-of-turn Decisions Log directly in chat.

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

7. **Steps**: Only when the user asks how you would approach the work (e.g. "how would you do it?"); once you explain the steps in chat, record them here too. Do not add by default.
8. **Decisions**: Running scratchpad for choices the agent makes during the build (fork points, deviations, routed-around blockers), matching the end-of-turn Decisions Log in `AGENTS.md`.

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

### 3. Write the task file, then build

Write the task file to a unique session-scoped path outside the repo: `~/.local/state/agent-tasks/<YYYY-MM-DD>-<slug>-<short-id>.md`. Link the path once in chat and pass it explicitly in any subagent or reviewer brief so concurrent sessions in the same checkout never collide.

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

## Session-scoped task files

Keep task files under `~/.local/state/agent-tasks/` (one unique file per session, outside the repo so it never dirties `git status` or collides with other threads in the same checkout). Old files (>30 days) are pruned by `/dream`.

## Related skills

- For prior-art research or drafting a second-opinion question for another agent, use `research`.
- If a correction or repeated workflow should become a skill, use `authoring-skills`.
