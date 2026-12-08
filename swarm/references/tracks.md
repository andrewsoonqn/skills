# Parallel Tracks and Domain Overlays

Spawn only the tracks a task earns. Give each worker the shared contract from [worker-base.md](worker-base.md) plus its track brief below.

## Track Templates

### 1. Research
- **When to spawn:** Unfamiliar library, recent SOTA, upstream conventions, or open design questions (do not rely on model weights alone).
- **Brief:** State the exact question, sources to inspect (live docs, recent papers, related repos, old rejected PRs), and desired output format. Require `model_id` + raw links/evidence. Read-only.

### 2. Implement / Experiment
- **When to spawn:** Settled slice with clear file/interface ownership in an isolated worktree/branch.
- **Brief:** State the target outcome, explicit interface contracts, owned files, linked task file/spec, and required checks. Do **not** dictate internal implementation splits.

### 3. Sanity-Check
- **When to spawn:** Before committing to a custom architecture or algorithm.
- **Brief:** Verify whether a standard library, existing repo pattern, or simpler off-the-shelf approach already solves the problem so the swarm does not reinvent the wheel. Read-only.

### 4. Moonshot (Optional)
- **When to spawn:** Competitive optimization or ambiguous high-upside problems where the main approach might hit a low ceiling.
- **Brief:** Independent branch exploring a materially different architecture or trick that could replace the main focus.

### 5. Blank-Context Red-Team (`hostile` and `direction`)
- **When to spawn:** As each worker branch finishes (async, non-blocking) or before scaling a design.
- **Brief (`hostile`):** Pass only `<base>...HEAD`, task-file/spec path, `"Follow code-review"`, and any matching domain `REVIEW.md`. Zero implementer rationale.
- **Brief (`direction`):** Ask *"What is the theoretical ceiling of this design vs the problem's upper bound? If perfecting it still falls short, flag a pivot."* Coordinator filters trivial nits before surfacing.

## Domain Overlays (How to Attach)

Attach an overlay to a worker brief only when that worker's slice touches the domain:

- **UI slice:** Tell the worker to follow `frontend-design` (and `t3-interaction` only for visual component choices in T3 Code), and pass `frontend-design/REVIEW.md` + captured screenshots to its blind reviewer.
- **Demo / deadline slice:** Tell the worker to follow `hackathon`, and pass `hackathon/REVIEW.md` to its reviewer before demoing.
- **Hard bug / perf regression:** Tell the worker to follow `matt-diagnosing-bugs` before editing.
- **Metric optimization:** Delegate the outer convergence loop to `goal-loop` (which calls `swarm` per cohort and uses `goal-loop/REVIEW.md`).
