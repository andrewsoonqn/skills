---
name: llm-evals
description: Design and build evals, offline benchmarks, and multi-turn simulations for LLM apps, agents, and skills. Use when evaluating non-deterministic AI behavior.
---

# LLM Evals

Evaluate non-deterministic LLM apps, agents, and skills with two complementary tiers: live multi-turn simulations for end-to-end trajectories, and frozen model-free offline benchmarks for fast CI checks.

## 1. Due Diligence First

Inspect the actual prompts, tool schemas, routing code, and runtime logs before writing eval code:

- **Specs:** Define testable behavioral requirements covering trigger precision (when it should and should not activate), multi-turn state carry-over, refusal/abstention/isolation boundaries, and latency or cost budgets.
- **Deterministic `checks` vs LLM `judge`:** Assert everything verifiable from state in code (tool calls and arguments, DB rows, file diffs, HTTP requests, exit codes, actual model ID, latency). Use an LLM judge only for natural-language judgment.
- **Observability gaps:** Identify anything that would force a judge to guess from a transcript and instrument it first so checks do not flake as `unverifiable`.
- **Parity and CI boundary:** Pin exact production models, temperature, prompts, and tool schemas. Keep ordinary CI free and deterministic (spec-to-case integrity checks, runner unit tests with fakes, offline benchmarks); run live model simulations on demand against preview/staging.

## 2. Two Eval Tiers

- **Tier 1 (Multi-turn simulations):** Pair a goal-driven mock persona (not a rigid script) with deterministic final-state `checks` and an LLM `judge`.
  - Measure **consistency** (`pass^k` or strict `K/N` thresholds, `100%` for safety/isolation invariants) rather than `pass@k` ("worked once in k tries").
  - Treat `unverifiable` verdicts as `fail` (an evidence-capture bug, not a reason to weaken the rubric).
  - Isolate ephemeral test state per run, capture full turn/tool/timing evidence, and support re-grading saved runs before re-running live calls.
  - Continuously convert real production or dogfooding failures into permanent regression cases.
- **Tier 2 (Offline component benchmarks):** For repeatable sub-mechanisms (retrieval, routing, classification, trigger matching):
  - **Two-stage blind query generation:** Generate fixtures/histories and test queries in separate prompts so the query generator never sees the fixture and phrasing cannot leak.
  - **Slice coverage:** Report per-slice scores (`direct`, `paraphrase_synonym`, `filter_or_constraint`, and 15-20% `unanswerable_or_negative` scoring refusal and false-positive rates) so averages do not hide regressions.
  - **Strict dev vs blind held-out split:** Tune on the dev set, but generate a separate blind held-out set without visibility into heuristics or thresholds and report held-out scores for merge decisions.

## 3. Guardrails

- Measure p50/p95 latency from the real deployment or preview host, not only localhost.
- Never silently substitute models or providers on failure; report the error or label any stand-in as non-production.
- Bind API keys via environment variables, never interpolated into shell command strings that logs echo.

## Verify

- Due diligence confirmed specs, deterministic vs judge split, and observability gaps before coding.
- Free CI checks cover spec-to-case integrity and runner unit tests with fakes.
- Any offline tuning reports scores on a separate blind held-out set, and baseline runs report per-slice pass rates, p50/p95 latency, and observed failure modes.
