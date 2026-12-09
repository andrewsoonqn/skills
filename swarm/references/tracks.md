# Parallel Tracks and Domain Overlays

Spawn only the tracks a task earns. Give each worker the shared contract from [worker-base.md](worker-base.md) plus its track brief below.

## Track Templates

### 1. Research
- **When to spawn:** Unfamiliar library, recent SOTA, upstream conventions, or open design questions.
- **Brief:** Tell the worker to follow `research`, and state the exact question, sources to inspect, and desired output format. Read-only.

### 2. Implement / Experiment
- **When to spawn:** Settled slice with clear file/interface ownership in an isolated worktree/branch.
- **Brief:** State the target outcome, explicit interface contracts, owned files, linked handoff/spec, and required checks. Do **not** dictate internal implementation splits.

### 3. Sanity-Check
- **When to spawn:** Before committing to a custom architecture or algorithm.
- **Brief:** Verify whether a standard library, existing repo pattern, or simpler off-the-shelf approach already solves the problem so the swarm does not reinvent the wheel. Read-only.

### 4. Moonshot (Optional)
- **When to spawn:** Competitive optimization or ambiguous high-upside problems where the main approach might hit a low ceiling.
- **Brief:** Independent branch exploring a materially different architecture or trick that could replace the main focus.

### 5. Blank-Context Review (`code-review` and `direction`)
- **When to spawn:** As each non-trivial worker branch finishes (async, non-blocking) or before scaling a design.
- **Brief (`code-review`):** Pass only `<base>...HEAD`, handoff/spec path, `"Follow code-review"`, and any matching domain `REVIEW.md`. Zero implementer rationale. Focus on severe bugs and spec breaches, not nits.
- **Brief (`direction`):** Ask *"What is the theoretical ceiling of this design vs the problem's upper bound? If perfecting it still falls short, flag a pivot."* Orchestrator filters trivial nits before surfacing.

## Domain Overlays (How to Attach)

Attach an overlay to a worker brief only when that worker's slice touches the domain:

- **UI slice:** Tell the worker to follow `frontend-design` and `walkthrough`, and pass `frontend-design/REVIEW.md` + captured screenshots to its blind reviewer.
- **Demo / deadline slice:** Build the decisive interaction first, wire the shortest end-to-end path through the riskiest real dependency, and keep seeded/mocked data visibly distinct from live results. Before demoing or submitting, pass these four readiness checks to the blind reviewer:
  1. Decisive interaction works end-to-end from a fresh start without hidden manual setup.
  2. Mocked or seeded data is visibly distinct from live results and nothing unverified is claimed as live.
  3. Error states degrade cleanly during a live demo.
  4. Pitch, slides, and status labels (`demo`, `ready for review`, `merged`, `live`) match what actually works right now.
- **Hard bug / perf regression:** Tell the worker to reproduce the failure first, prove fail-to-pass, and reset cleanly if two attempts fail.
- **Metric optimization:** Delegate the outer convergence loop to `goal-loop` (which calls `swarm` per cohort and uses `goal-loop/REVIEW.md`).
