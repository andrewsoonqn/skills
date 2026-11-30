---
name: authoring-skills
description: Andrew's personal process and guardrails when creating or revising a skill. Layers on top of reflect (mining lessons) and matt-writing-for-agents (writing agent prose). Referenced by other skills.
disable-model-invocation: true
---

# Authoring skills

This skill defines Andrew's personal process for creating or revising a skill. Use:
- `reflect` to mine a session transcript for durable lessons.
- `matt-writing-for-agents` for how to structure and write agent prose (context pointers, progressive disclosure, checkable completion criteria, leading words instead of bans, pruning no-ops).
- This skill for Andrew's workflow constraints, landing location, and approval gate.

Prefer a lint, check, or script over skill prose whenever a lesson can be enforced deterministically.

## When to make a skill
- The same workflow has come up two or more times, or
- The user made a correction they never want to repeat.

Do not turn a one-off into a skill.

## Andrew's guardrails

- **Ask smartly**: Use open-ended questions for unbounded intent, taste, or scope; use numbered options only for finite, discrete choices.
- **Propose before promoting**: Propose the exact wording and wait for a yes before promoting a skill to live or adding a standing rule to `AGENTS.md`.
- **Keep skills generic**: No assistant-specific trivia, no private anecdotes, and no one-repo-only steps unless the skill is explicitly repo-local.
- **Include a short verify step** in every skill.
- **Frontmatter**: `name`, a sharp `description` (when to use and when to stay quiet), and `disable-model-invocation: true` for manual-only skills.

## Where skills live (`.drafts/` first)

- The source of truth is `~/.agents/skills/` on Andrew's Mac (flat top-level `<name>/SKILL.md` directories).
- **All new skills land in `~/.agents/skills/.drafts/<name>/SKILL.md` first** so harnesses do not auto-discover them before review.
- Move a draft to `~/.agents/skills/<name>/SKILL.md` only after Andrew reviews and approves it.

## Verify
- A later agent can follow the skill without the original chat.
- The description triggers at the right time and stays quiet when it should.
- No invented facts, and no live skill or standing rule was saved without a yes.
