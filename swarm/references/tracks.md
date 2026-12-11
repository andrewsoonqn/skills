# Evidence and domain requirements

- **Research:** Model weights are frozen. An unfamiliar library may not be well represented in training; current APIs, upstream conventions, and recent state-of-the-art results may have changed since. For open design questions, check what the available evidence supports. Follow `research`. Cite primary sources for material claims, distinguish findings from inference, and identify unresolved questions or contrary evidence. For a proposed custom solution, check whether the repo or a standard library already supplies it.
- **Implementation:** Verify the agreed behavior and interfaces, including where independently changed pieces meet.
- **Moonshot (optional):** In competitive optimization or a high-upside problem where the current approach may hit a ceiling, a materially different approach is worth exploring. Compare alternatives on the same task and criteria. For a proposed pivot, identify the limit of the existing approach and the evidence for it.
- **Adversarial code review:** Use the diff and spec in fresh context without the implementer's rationale. Return demonstrable failures: the triggering case, expected behavior, and evidence of actual behavior. Distinguish unverified concerns from findings. No demonstrated failures is a valid result.

## Domain Overlays (How to Attach)

Attach an overlay to a worker brief only when that worker's slice touches the domain:

- **UI slice:** Tell the worker to follow `frontend-design` and `walkthrough`, and pass `frontend-design/REVIEW.md` + captured screenshots to its blind reviewer.
- **Demo / deadline slice:** Build the decisive interaction first, wire the shortest end-to-end path through the riskiest real dependency, and keep seeded/mocked data visibly distinct from live results. Before demoing or submitting, pass these four readiness checks to the blind reviewer:
  1. Decisive interaction works end-to-end from a fresh start without hidden manual setup.
  2. Mocked or seeded data is visibly distinct from live results and nothing unverified is claimed as live.
  3. Error states degrade cleanly during a live demo.
  4. Pitch, slides, and status labels (`demo`, `ready for review`, `merged`, `live`) match what actually works right now.
- **Hard bug / perf regression:** Tell the worker to reproduce the failure first, prove fail-to-pass, and reset cleanly if two attempts fail.
- **Metric optimization:** Delegate the outer convergence loop to `goal-loop` (see `goal-loop/REVIEW.md`).
