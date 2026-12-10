---
name: llm-evals
description: Design and build evals, offline benchmarks, and multi-turn simulations for LLM apps, agents, and skills. Use when evaluating non-deterministic AI behavior.
---

# LLM Evals

Build evaluations for non-deterministic LLM behavior using two complementary tiers: Tier 1: End-to-end simulation tests behavior across a task; Tier 2: Component eval tests one mechanism in isolation. Read [references/architecture.md](references/architecture.md) for the generic spec/case schema, runner lifecycle, and blind dataset rules before implementing.

## 1. Due Diligence Before Writing Eval Code

**Escape hatch (small single-metric script or quick before/after check):** Skip the formal 4-part written audit and go straight to deterministic checks plus held-out cases.

Inspect the actual prompts, tool schemas, routing code, and runtime logs first (never guess). Present a short audit before building:

1. **Behavioral specs:** List concrete testable requirements (`id` + 1-sentence `statement`), covering trigger precision (when it should and should not activate), multi-turn/stateful carry-over, refusal/abstention/isolation boundaries, and latency or cost budgets.
2. **Deterministic `checks` vs LLM `judge`:** Never use an LLM judge for anything verifiable from state (tool calls and arguments, DB rows, file diffs, HTTP requests, exit codes, provider metadata, latency). Reserve LLM grading strictly for natural-language judgment.
3. **Observability gaps:** Identify every check that would force a judge to guess from a transcript (which model ran, raw tool arguments, async job completion). Add the missing runtime instrumentation first so checks do not flake as `unverifiable`.
4. **Production parity and CI boundary:** Pin exact production models, temperature, prompts, and tool schemas. Keep ordinary CI free and deterministic (schema/catalog checks + offline benchmarks); run live model simulations on demand against preview/staging.

## 2. Choose the Eval Tier(s)

- **Tier 1: End-to-end simulation.** Use multi-turn simulations to test how the agent handles a task across turns. Give the simulated user a goal rather than a fixed script. Choose the grader for each question. For "Did the agent save the file?", check the file system. For "Was the explanation clear?", ask an LLM judge to read the reply. Repeat runs (`runs: N`, `pass: K/N`, using `100%` for safety/isolation invariants), treat `unverifiable` as `fail` (an evidence-capture bug), and support `--regrade` on saved runs.
- **Tier 2: Component eval.** Use for repeatable sub-mechanisms (retrieval, routing, classification, skill trigger matching). Generate queries in **two blind stages** (query generator never sees the fixture/history) so phrasing does not leak, include a 15-20% negative/unanswerable slice, and enforce a strict **dev/tuning set vs blind held-out set** split (never claim an improvement from a dev score).

## 3. Operational Guardrails

- **Real-environment latency:** Measure p50/p95 from the real deployment/preview host, not only localhost.
- **No silent model swaps:** If a target model or endpoint fails, report the error and stop (or explicitly label any stand-in as non-production).
- **Secret hygiene:** Pass API keys via environment variables, never interpolated into shell command strings that logs echo.
- **Regrade before re-running:** When a rubric is ambiguous, fix the rubric and verify with `--regrade` on saved runs before paying for a new live run.

## Verify

- Due diligence audit confirmed specs, deterministic vs judge split, and observability gaps before coding.
- Free CI gate validates spec-to-case integrity (`specs.yaml` <-> cases) and runner unit tests with fakes.
- Any offline tuning reports scores on a separate blind held-out set, not only the dev set.
- Baseline run reports per-case/slice pass rates, p50/p95 latency, observed failure modes, and caveats.
