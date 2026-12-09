---
name: code-review
description: Code review of a branch, PR, uncommitted diff, or commit range ("review since X"). Checks spec adherence, test quality, and adversarial failure modes.
---

# Code Review

Read-only review of a diff against its spec, test-quality bar, and concrete failure modes. Report **Severe**, **Warnings**, and **Info** separately, grounded in exact code and spec evidence.

## Process

### 1. Pin the diff and context

1. Resolve the review target: a commit range (`git diff <base>...HEAD` and `git log <base>..HEAD --oneline`), a PR diff, or uncommitted changes (`git diff` plus untracked files). Confirm the ref resolves and the diff is non-empty before reviewing.
2. Locate the spec in order:
   1. A handoff, user brief, PR description, or issue reference passed in the prompt or commit messages.
   2. A matching doc under `docs/` or `specs/`.
   If no spec exists, note `No spec available` and still check diff coherence and scope creep.
3. Read repo rules (`AGENTS.md`, `CONVENTIONS.md`, `LANDMINES`) if present. Documented repo rules override generic heuristics.

### 2. Inspect read-only across three axes

Keep the review strictly read-only: inspect files, diffs, tests, and scripts directly without editing files, committing, or pushing. Read the actual changed code and tests rather than relying on PR summaries or implementer claims. Run all three axes yourself without nesting subagents.

- **Spec and scope**: Check for missing or partial requirements, unasked behavior (scope creep), wrong implementations, and new tests whose expected outcomes assume details the spec never stated (catching code and tests agreeing on the same wrong interpretation). Quote the exact spec line for each finding.
- **Test quality**: When the diff adds, modifies, or omits tests, follow `writing-tests` ([`../writing-tests/SKILL.md`](../writing-tests/SKILL.md)). Flag tautological, implementation-coupled, or redundant tests, deterministic requirements left untested, or judgment/visual criteria forced into synthetic unit tests, and verify that meaningful negative, security, and concurrency regressions stay intact.
- **Adversarial and reliability**: Hunt concrete bugs at async/state lifecycles, system boundaries, error paths, and security seams. Read [`references/adversarial-checklist.md`](references/adversarial-checklist.md) for boundary and lifecycle probes.
- **Disallowed punctuation**: Run `~/.agents/scripts/check-punctuation --diff` (passing the commit range for a branch/PR diff) to flag newly added em/en dashes, curly quotes, or middle dots in prose and UI copy.
- **Domain reviewer (`<skill>/REVIEW.md`)**: If the change touches a domain whose skill ships a sibling `REVIEW.md` (such as `~/.agents/skills/frontend-design/REVIEW.md` for UI screenshots/video, `goal-loop/REVIEW.md` for metric loops, or `authoring-skills/REVIEW.md` for `AGENTS.md`, skills, and harness/prompt configs), load and apply that rubric too.

Skip anything linters, formatters, or typecheckers already enforce, and skip intentional exclusions documented in the spec or repo.

### 3. Report findings

Group output under three tiers (omit empty sections):

- `## Severe` (blocks merge, triggers fix round): High-confidence bugs, spec breaches, security or reliability defects, untested deterministic requirements, or broken/tautological tests that mask bugs.
- `## Warnings` (verify or waive, does not force extra fix rounds): Plausible edge-case failures, secondary test gaps, performance caveats, or risky smells.
- `## Info` (FYI / taste, never blocks): Optional clarity, maintainability, or style notes.

Keep the report concise (under 400 words unless the diff is large).

- Assign stable reference codes (`F1`, `F2`, ...) when reporting three or more findings.
- Format every item as: `what you saw -> evidence (file:line or spec quote) -> smallest useful fix`.
- State epistemic limits explicitly: a static read-only review does not establish runtime or host proof.
- End with a one-line verdict: counts of Severe, Warnings, and Info items, and whether the change is ready or blocked.

### 4. Bound review-fix rounds

Target 1-2 review-fix rounds (default one). Continue past round two only while `Severe` findings are actively shrinking; if only `Warnings` or `Info` remain or two consecutive rounds fail to converge, stop and escalate the remaining findings to the orchestrator (or user). On follow-up rounds, scope the review to the fix delta, prior findings, and any explicitly refuted objections so settled points are not re-raised.

## Verify

- Fixed diff target resolved and actual changed files and tests were read directly.
- Every finding cites concrete `file:line` or spec evidence and includes a smallest useful fix.
- Findings are separated into Severe, Warnings, and Info; tooling-enforced nits are omitted; unrun runtime checks are never claimed as proven.
- No files were edited, committed, or pushed during the review.
