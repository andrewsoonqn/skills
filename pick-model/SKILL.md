---
name: pick-model
description: Model profiles, eval findings, and selection nuances for choosing a model, provider, and thinking effort on a subagent or delegated task.
---

# Pick Model

Choose the model, provider, and thinking effort for a delegated task using the empirical strengths, failure modes, and latency tradeoffs below rather than a rigid table. Per-session overrides in the user's prompt always take precedence (for example, when burning a specific provider's weekly quota).

Use the Codex harness for OpenAI models. In T3, select `codex` with the bare model ID and `reasoningEffort`. Pi agents cannot switch harnesses. Use a Codex delegation for OpenAI work rather than a Pi model override.

## Model profiles (from local evals)

### `codex` / `gpt-6.3-astra` - fast general-purpose workhorse
- **Best for:** Repo scouting, docs/API research (`reasoningEffort: "low"`), and fast read-only static diff review (`reasoningEffort: "medium"`).
- **Historical evidence:** Pi `gpt-6.2-astra` scored 21/21 on static diff reviews at `medium` (5.3s median, 7.1s p90) across spec drift, race conditions, security traversal, lease fencing, and clean controls.
- **Nuance:** Same model family as `gpt-6.2-sol`, so pair with a cross-family reviewer when auditing `gpt-6.2-sol` output to avoid shared blind spots.

### `pi` / `soclaas/x-test-2` (DeepSeek V4.1 Flash) - cross-family static reviewer
- **Best for:** Blind or adversarial cross-family static diff review (`thinking: "medium"`) with zero OpenAI/Antigravity quota cost.
- **Evidence:** Matched `gpt-6.2-astra` at 21/21 on static diff reviews at `medium` (10.0s median, 13.8s p90) and edged out Astra on subtle spec-drift catches in earlier trials.
- **Nuance:** **Keep out of multi-turn tool-calling execution.** In executable verification trials at `low`, it passed 24/24 but ran 5x slower (22.2s median, 40.1s p90) than `x-test-1`.

### `pi` / `soclaas/x-test-1` (GLM 5.3 Flash) - fast tool-calling verifier and mechanical executor
- **Best for:** Executable build, test, and runtime verification, plus bounded mechanical edits (`thinking: "low"`), at zero OpenAI/Antigravity quota cost.
- **Evidence:** Scored 24/24 in 4.1s median / 7.6s p90 (nearly 2x faster than `gpt-6.2-sol:low` at 7.9s and 5x faster than `x-test-2:low` at 22.2s), with honest pass/fail reporting on exit-code and blocked-environment traps.
- **Nuance:** Keep to bounded verification and mechanical tasks; do not use for ambiguous architecture or deep debugging.

### `pi` / `soclaas/qwen3.8:27b` - additive parallel research lane
- **Best for:** Running in parallel alongside the primary Astra researcher (`thinking: "medium"`) when broader open-source ecosystem or non-English source coverage helps.

### `codex` / `gpt-6.2-sol` - deep-code specialist
- **Best for:** Hard bugs, concurrency/race conditions, and complex architecture (`reasoningEffort: "medium"`, escalate to `"high"` on hard bugs).
- **Nuance:** Slowest and heaviest option in the OpenAI lineup; avoid spending it on scouting, mechanical edits, or routine verification where Astra or `x-test-1` match accuracy at much lower latency.

## Selection guidelines

- **Match thinking effort to ambiguity:** Use `low` for bounded recon, verification, and mechanical work; `medium` for static review, research synthesis, and standard complex coding; reserve `high` for genuinely hard bugs or subtle concurrency.
- **Cross-family review:** Prefer a different model family from the implementer for blind or adversarial reviews so shared blind spots do not mask bugs.
- **Quota awareness:** SoCLaaS models (`x-test-1`, `x-test-2`, `qwen3.8:27b`) use zero OpenAI/Antigravity quota (check live SoCLaaS limits via `/api-key/budget` or `soclaas` CLI).
- **No silent swaps:** Do not switch away from a user-requested model or provider silently; if unavailable, report it and ask before substituting.
- **Provenance:** Record `model_id` alongside research notes and experiment logs when mixing model families.
