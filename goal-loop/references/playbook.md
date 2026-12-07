# Goal Loop Playbook

Detailed reference for `goal-loop`. Load when setting up a new optimization loop or diagnosing a stalled cohort.

## 1. `experiments.jsonl` Schema

One JSON object per line, append-only:

```json
{
  "run_id": "gen2-h3",
  "generation": 2,
  "model_id": "gemini-4-neon",
  "hypothesis": "SIMD byte-scanning for timestamp parsing",
  "status": "fail",
  "metric_total": 1.42,
  "metric_breakdown": {"parse_ms": 980, "join_ms": 440},
  "failure_cause": "implementation_bug: misaligned load panicked on trailing chunk; idea still promising",
  "raw_evidence_path": "artifacts/gen2-h3-profile.txt"
}
```

- `status`: `"win"`, `"fail"`, `"ablation"`, or `"dropped"`.
- `failure_cause`: required (non-empty, >= 12 chars) whenever `status` is `"fail"` or `"dropped"`. Prefix with one of: `method_wrong:`, `implementation_bug:`, `high_variance:`, `ceiling_hit:`, or `env_blocker:`.

## 2. Single-Variable Ablations

When a composite score moves or stalls, run controlled single-variable submissions (change one header, restore one module, isolate one input group) with `status: "ablation"` and record `metric_breakdown` so the next Ideator pass targets the actual bottleneck.

## 3. Loop Guardrails (Paired Opposite Failures)

Use judgment rather than rigid rules:
- **Drift vs premature drop:** Avoid polishing 1-in-a-quadrillion edge cases or writing verbose docs, **and** avoid killing a promising idea after one weak run caused by an implementation bug.
- **Strict monotonicity vs local optima:** Require strict improvement for final promotion, **and** allow intermediate branches to temporarily break correctness when testing a high-upside architectural jump, then repair backward.
- **Stall handoff:** If an agent stalls on a mechanical step, hand that step to the human and send the agent to read papers or analyze profiling data in parallel.
