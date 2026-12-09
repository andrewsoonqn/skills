---
name: never-again
description: Fix a mistake across the whole repo and harden the harness so the same class of mistake cannot recur.
disable-model-invocation: true
---

# Never Again (Harness Hardening)

Principle: **`Agent = Model + Harness`** (Viv Trivedy, *The Anatomy of an Agent Harness*, `langchain.com/blog/the-anatomy-of-an-agent-harness`) and **"never again" harness engineering** (Mitchell Hashimoto, *My AI Adoption Journey*, `mitchellh.com/writing/my-ai-adoption-journey`). Whenever an agent makes a repeatable mistake, do not stop at fixing one spot or adding a polite prose reminder: sweep siblings and engineer the harness so that class of error fails loudly before human review.

## 1. Classify Root Cause and Proportionality

1. State *why* the mistake happened and **where** it lives (code, prompt/skill wording, or harness/tooling - a code linter cannot fix a bad skill prompt).
2. **Proportionality gate:** Decide whether this is a repeatable class of failure or a true one-off typo. If it is a one-off with no systemic cause, fix the instance and sibling spots only, and do not add noisy rules or lints.
3. **Pick scope:** Decide whether the guard belongs `repo-only` or `global` (`~/.agents`) so repo-specific rules do not leak globally.

## 2. Blast-Radius Sweep

1. Search the affected area (and `~/.agents/` if it is a workflow/config mistake) for sibling occurrences of the same pattern.
2. Fix confirmed sibling occurrences in the same pass when proportional; leave unrelated areas untouched.

## 3. Enforcement Ladder

Choose the **most deterministic, lowest-context** mechanism that prevents recurrence, then present the root cause, proposed sibling fixes, and proposed guard for user approval before editing files:

1. **Deterministic code/check (preferred):** Add a type, schema, linter rule, regression test, or check script (for example `authoring-skills/scripts/check-skills.rb` for skill rules).
2. **Review rubric or skill (only when judgment is required):** Add a crisp check to `code-review/SKILL.md`, a domain `REVIEW.md`, or the relevant skill.
3. **`AGENTS.md` prose (last resort):** Propose the exact 1-line addition.
4. **No silent bypasses:** Never satisfy a guard with a bare suppression (`eslint-disable`, `noqa`, `ts-ignore`, `skip`, `xfail`) without an explicit reason; fix the underlying code.

## 4. Apply After Approval and Prove the Guard Catches It

Wait for the user's confirmation on which sibling fixes and guards to apply before editing. Then:

1. Apply the approved fixes and guard cleanly, verifying the guard fails on the broken pattern and passes on the fixed state.
2. Report the root cause, every sibling fixed, the new guard added, and the verification proof.

## Verify

- User approved the proposed sibling fixes and guard before any files were edited.
- Affected sibling occurrences were swept and fixed proportionally.
- Deterministic enforcement (lint/test/script) was preferred over prose wherever possible.
- The new guard was verified to catch the original failure mode before closing.
