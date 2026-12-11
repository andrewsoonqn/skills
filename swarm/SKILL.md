---
name: swarm
description: Split work across independent briefs, compare attempts on the same brief, or combine both.
disable-model-invocation: true
---

# Swarm

A swarm can cover different slices, race independent attempts on the same brief, or mix both. For coverage, report what was and was not covered. For a race, compare attempts against the same acceptance criteria. Concurrent writes need separate ownership or isolated checkouts.

Use the [shared worker contract](references/worker-base.md) for delegated work. [Evidence and domain requirements](references/tracks.md) describe what the result needs, not who produces it.

1. **Gate non-trivial merges with blind async review:** As each non-trivial worker branch finishes, spawn a fresh, blank-context async review subagent passing **only** `<base>...HEAD`, the handoff/spec path, `"Follow code-review"`, and any matching domain `REVIEW.md` (`frontend-design/REVIEW.md` + captured screenshots for UI, `goal-loop/REVIEW.md` for metric loops), with zero implementer rationale or parent chat history. Escape hatch: skip spawning a reviewer for mechanical or trivial slices where tests/lint suffice. Keep other workers and tracks moving with no global barrier; gate only the merge of that branch on its reviewer returning. Follow `code-review`'s convergence rules for fix rounds.
2. **Integrate and verify:** Merge reviewed branches cleanly and run integration checks across seams.
3. **Stay autonomous until done, then hand back:** Do not hand back on partial progress. Keep diagnosing failures, re-dispatching stalled workers, and routing around non-blocking issues until every agreed acceptance check and blind review gate passes, or a genuine user-only blocker halts all remaining work. Only then hand back the merge/deploy call with diffs, verification results, and any routed-around blockers.

## Verify

- Every worker brief contained zero invented constraints outside the user's approved scope.
- Every non-trivial merged worker branch passed a blind async review (`code-review` + matching domain `REVIEW.md`) with spec-enforcing tests only and zero unrequested doc bloat.
