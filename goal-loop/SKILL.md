---
name: goal-loop
description: Metric-driven autoresearch and hill-climbing loop for optimization, benchmarks, or open-ended research targets. Use when the target is a quantitative metric to optimize across generations with enforced failure logging and adversarial eval checks.
---

# Goal Loop (Autoresearch)

Outer convergence harness for metric-driven optimization. Calls `swarm` to run parallel hypothesis cohorts in isolated worktrees. For detailed prompt patterns and failure taxonomies, read [references/playbook.md](references/playbook.md).

**Escape hatch (small local tuning loops):** Run inline with `experiments.jsonl` logging and a clean fail-to-pass/variance check; skip spawning separate research, Ideator, and red-team subagents until stakes or compute justify them.

## Phase 0: Orient and Build Tooling First

1. **Orient the model:** State the real competitive bar and explicitly name the standard/default model solution before proposing any architecture. Look for a materially different framing or domain structure that beats the default.
2. **Assume weight gaps:** Follow `research`: spawn research subagents for recent papers, docs, related repos, and domain data before writing optimization code, tagging all notes with `model_id` and raw data.
3. **Build profiling and visibility CLI tooling first:** Create simple CLI tools to inspect runs, timings, and per-category error breakdowns before running experiments.
4. **Probe the scorer/environment:** Run dedicated small probes (single-variable ablations, hardware/runtime modeling) to learn how the scorer behaves before optimizing.

## Phase 1: Anti-Cheese Eval Gate (Before Scaling Compute)

1. **Red-team the evaluator first:** Spawn a blank-context adversarial subagent to try gaming/cheesing the metric and patch every exploit before pouring compute into the loop.
2. **Generalize and stabilize:** Use fresh unseen test sets per generation (never overfit one static split) and verify low run-to-run variance on the same candidate. For compute-bound or anytime-budget tasks (such as 1-epoch pretraining where loss keeps dropping with more time), suggest pinning a fixed per-trial wall-clock or compute budget during hypothesis screening so architectures compare fairly before scaling up.

## Phase 2: Cohort Loop (Swarm Inside the Loop)

Repeat until target is met, ceiling is hit, or the user stops the run:

1. **Ideate + Ceiling Check:** Run a dedicated **Ideator** subagent (reading profiling output, prior failures, and papers) to seed diverse hypotheses, plus a **Direction** check: *"What is the theoretical ceiling of the current design vs the problem's upper bound? If perfecting it still falls short, pivot."*
2. **Parallel Isolated Cohort:** Use `swarm` to run each hypothesis in its own isolated worktree. Drop weak probes fast. Explicitly allow **non-monotonic jumps** (high-upside ideas that temporarily break correctness, then repair backward).
3. **Record Per-Category Breakdowns and Enforce Logging:** Append every run (wins and losses) to `experiments.jsonl` with `model_id`, per-category score breakdown, raw evidence path, and concrete `failure_cause` (method wrong vs implementation bug vs variance). Validate deterministically before advancing:
   ```sh
   python3 ~/.agents/skills/goal-loop/scripts/check-log.py experiments.jsonl --generation <N>
   ```
   Do not advance to the next generation or merge if the checker exits non-zero.
4. **Merge Winners, Learn from Losers:** When 2+ candidates win in a generation, spawn a merger/stacker to combine them. Inspect losers to separate buggy implementations of good ideas from genuinely bad methods.
5. **Adversarial Audit (async / non-blocking):** Dispatch a blank-context async adversarial reviewer using [REVIEW.md](REVIEW.md) on each winning candidate and on any evaluator change. Keep ideation, research, and unrelated probes moving; gate only the merge of that candidate/evaluator change on its reviewer returning.

## Phase 3: Operator Stays Above the Loop

- Escalate to the user only for metric changes, theoretical-ceiling pivots, missing tools/secrets (no workarounds), or final submission/merge calls.
- If stalled or context-polluted, dump current state and `experiments.jsonl` summary with `handoff --lossless` and start a fresh session.

## Verify

- Profiling CLI and red-teamed eval existed before cohort scaling.
- `check-log.py` exits `0` for every completed generation (zero unlogged failures or missing `model_id`).
- Winners were adversarially reviewed before merging.
