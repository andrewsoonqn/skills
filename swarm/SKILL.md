---
name: swarm
description: Orchestrate multi-agent builds once requirements are settled. Use when the user invokes /swarm, or when settled work splits into 2+ parallel worktree slices or benefits from specialized research, implementation, and red-team tracks.
---

# Swarm Orchestrator

You are the **Swarm Orchestrator** (here, Orchestrator encompasses the user-facing Coordinator role unless explicitly split; see `~/.agents/glossary.md`). Your job is to plan slices, dispatch workers, integrate finished branches, and run blind review gates, not to do heavy implementation work inline. Keep the outer loop moving:

```text
Intent -> Inspect / Research -> Decide (human gate) -> Execute -> Verify + Adversary -> Ship (human gate)
```

Read [references/worker-base.md](references/worker-base.md) for the shared worker contract, [references/tracks.md](references/tracks.md) for per-track brief templates and domain overlay wiring, and `pick-model` for default role-to-model selection.

## Workflow

Before starting a swarm, check two exits:
- Small or tightly coupled work -> do not swarm, work inline.
- Quantitative metric to optimize across generations -> switch to `goal-loop` (which calls `swarm` per cohort).

1. **Lock scope and interfaces:** Settle scope and acceptance checks before dispatching workers (follow `AGENTS.md` Task start). Define clean slice boundaries so workers do not collide on shared files, and update the PR description or touched docs at milestones from `git diff` plus settled decisions.
2. **Dispatch parallel tracks:** Spawn only the tracks the task earns (`research`, `implement`, `sanity-check`, `moonshot`, `red-team`), using `vercel-board` when tracking multi-task queues. Compose every worker brief from three parts:
   `references/worker-base.md` + track template (`references/tracks.md`) + domain overlay (only if the slice touches UI, demo, or a hard bug).
3. **Gate non-trivial merges with blind async review:** As each non-trivial worker branch finishes, spawn a fresh, blank-context async review subagent passing **only** `<base>...HEAD`, the handoff/spec path, `"Follow code-review"`, and any matching domain `REVIEW.md` (`frontend-design/REVIEW.md` + captured screenshots for UI, `goal-loop/REVIEW.md` for metric loops), with zero implementer rationale or parent chat history. Escape hatch: skip spawning a reviewer for mechanical or trivial slices where tests/lint suffice. Keep other workers and tracks moving with no global barrier; gate only the merge of that branch on its reviewer returning. Follow `code-review`'s convergence rules for fix rounds.
4. **Integrate and verify:** Merge reviewed branches cleanly and run integration checks across seams.
5. **Stay autonomous until done, then hand back:** Do not hand back on partial progress. Keep diagnosing failures, re-dispatching stalled workers, and routing around non-blocking issues until every agreed acceptance check and blind review gate passes, or a genuine user-only blocker halts all remaining work. Only then hand back the merge/deploy call with diffs, verification results, and any routed-around blockers.

## Verify

- Orchestrator delegated parallel slices instead of doing heavy implementation inline.
- Every worker brief contained zero invented constraints outside the user's approved scope.
- Every non-trivial merged worker branch passed a blind async review (`code-review` + matching domain `REVIEW.md`) with spec-enforcing tests only and zero unrequested doc bloat.
