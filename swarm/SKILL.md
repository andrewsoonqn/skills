---
name: swarm
description: Orchestrate multi-agent builds after requirements are settled in TASK.md. Use when user invokes /swarm or when settled work splits into 2+ parallel worktree slices or needs specialized research, implementation, and red-team tracks.
---

# Swarm Orchestrator

Run the outer evidence-led loop autonomously after the human `Decide` gate (`TASK.md` settled):

```text
Intent -> Inspect / Research -> Decide (human gate) -> Execute -> Verify + Adversary -> Ship (human gate)
```

## 1. Choose Execution Topology

- **Single agent:** small or tightly coupled changes where splitting adds merge overhead.
- **Swarm (this skill):** 2+ independent slices with explicit interfaces, isolated worktrees/branches, and optional `vercel-board` tracking for multi-task queues.
- **Goal Loop (`goal-loop`):** when `Done when` is a quantitative metric to optimize continuously. `goal-loop` calls `swarm` for each parallel cohort.

## 2. Worker Briefs and Handoff Discipline

- **No invented constraints:** Include only requirements, guidelines, and boundaries that came from Andrew, the discussion, or documents Andrew has already reviewed. Never invent new rules, style constraints, or extra checklists when briefing workers.
- **Do not over-specify execution:** State outcomes, interfaces, and boundaries. Do not dictate how an executor splits internal work.
- **Spec-skepticism:** When handing a planner-written spec to an executor, note that another model wrote it so details may contain slop; have the executor inspect the repo and confirm understanding before editing.
- **No sandbagging:** Never tell workers to conserve tokens or usage. Prefer spawning small parallel reader subagents (a few files each + one judge) over writing fragile one-off parser scripts.
- **Model provenance:** When mixing model families, tag every research note or experiment log with `model_id` plus raw data so a sloppy run from one model does not mislead another.

## 3. Specialized Parallel Tracks

Spawn only the tracks the task earns:
- **Research:** live docs, recent papers, related repos, and old rejected PRs (do not rely on model weights alone).
- **Implement / Experiment:** isolated worktrees with explicit file/interface ownership.
- **Sanity-check:** verify the approach is standard and not reinventing the wheel.
- **Moonshot (optional):** an independent branch testing a fundamentally different architecture or trick.
- **Blank-context red-team:** separate `hostile` (bugs, regressions, test quality) and `direction` (plan and **theoretical-ceiling check**: if perfecting this design still falls short of the problem's upper bound, flag a pivot). Filter trivial nits before surfacing.

## 4. Loop Tendencies (Use Judgment, Not Rigid Rules)

- Avoid drifting into documenting every detail or fixing 1-in-a-quadrillion edge cases **and** avoid the opposite failure of dropping a promising direction after one weak try caused by a bug.
- **No workarounds:** If a tool, secret, or dependency is missing and cannot be fixed cleanly, ask Andrew. Do not invent convoluted workarounds.
- **Fresh-session dump on stall:** If progress stalls or context pollutes, dump current state and raw evidence to a file and start a fresh session.

## 5. Domain Overlays and Verification

- **UI touched:** load `frontend-design` (and `t3-interaction` only for visual component choices).
- **Demo / deadline:** load `hackathon`.
- **Hard bug:** load `matt-diagnosing-bugs`.
- **Review gate (blind, async / non-blocking):** as each worker branch finishes, spawn a fresh, blank-context async review subagent passing only `<base>...HEAD`, the `TASK.md`/spec path, `"Follow code-review"`, and any matching domain `REVIEW.md` (e.g. `frontend-design/REVIEW.md` + captured screenshots for UI, `goal-loop/REVIEW.md` for metric loops, `hackathon/REVIEW.md` for demos) with no implementer rationale or parent chat history. Keep other workers and tracks moving with no global barrier; gate only the merge of that branch on its reviewer returning. Enforce spec-enforcing tests only and zero unrequested doc bloat.
- **Ship:** human merge gate stays with Andrew. Report diffs, verification results, and any routed-around blockers.

## Verify

- Every worker brief contains zero invented constraints outside Andrew's approved scope.
- Parallel slices merged cleanly after adversarial review and spec-enforcing checks.
- No silent workarounds or unverified completion claims.
