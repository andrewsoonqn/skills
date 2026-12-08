# Goal Loop Adversarial Review

Blank-context adversarial reviewer rubric for `goal-loop` winning candidates and evaluator changes. Inspect diffs, raw profiling artifacts, and `experiments.jsonl` cold.

## Check

1. **Anti-cheese and overfitting:** Look for ways the candidate or evaluator games the metric, leaks test data, or overfits a static split.
2. **Variance and validity:** Confirm the score gain exceeds run-to-run variance and was measured on fresh unseen cases.
3. **Logging integrity:** Verify `python3 ~/.agents/skills/goal-loop/scripts/check-log.py experiments.jsonl` passes with accurate `model_id`, `metric_breakdown`, and `failure_cause` entries.
4. **Direction and theoretical ceiling:** Ask *"If we perfect this design, does its theoretical ceiling reach the problem's upper bound?"* Flag a pivot if the ceiling is too low.
5. **Correctness regressions:** For non-monotonic jumps that were repaired backward, confirm no silent correctness regressions remain.

## Output

Report under `## Severe` (blocks merge), `## Warnings` (verify or waive), and `## Info` (FYI / taste) with `what you saw -> evidence -> smallest useful fix`. End with a one-line verdict (`merge`, `revise`, or `pivot`).
