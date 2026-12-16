---
name: pick-model
description: Model profiles, eval findings, and selection nuances for choosing a model, provider, and thinking effort on a subagent or delegated task.
---

# Pick Model

Choose the model, provider, and thinking effort for a delegated task using the empirical strengths, failure modes, and latency tradeoffs below rather than a rigid table. Per-session overrides in the user's prompt always take precedence (for example, when burning a specific provider's weekly quota).

Use the Codex harness for OpenAI models. In T3, select `codex` with the bare model ID and `reasoningEffort`. Pi agents cannot switch harnesses. Use a Codex delegation for OpenAI work rather than a Pi model override.

## Model profiles (Nov-Dec 2026 local evals)

### `codex` / `gpt-6.3-astra` - fast general-purpose workhorse
- **Best for:** Repo scouting, docs/API research (`reasoningEffort: "low"`), and fast read-only static diff review (`reasoningEffort: "medium"`).
- **Strengths:** High accuracy and low latency on static diff reviews across spec drift, race conditions, security traversal, lease fencing, and clean controls (measured on `gpt-6.2-astra` before upgrading to `gpt-6.3-astra`).
- **Nuance:** Same model family as `gpt-6.2-sol`, so pair with a cross-family reviewer when auditing `gpt-6.2-sol` output to avoid shared blind spots.

### `pi` / `soclaas/deepseek-v4.1-flash` (DeepSeek V4.1 Flash 1214) - cross-family static reviewer
- Use `medium` for an independent static diff review.
- The previously tested DeepSeek model matched Astra on static reviews but took about five times as long as GLM on executable verification at `low`. Recheck multi-turn tool use on 1214 before relying on that comparison.

### `pi` / `soclaas/glm-5.3-flash` (GLM 5.3 Flash) - fast verification and mechanical edits
- Use `low` for builds, tests, runtime checks, and bounded edits. Reserve ambiguous architecture and deep debugging for Sol.
- GLM was the fastest verifier in local trials, about twice as fast as `gpt-6.2-sol:low`. It reported failed commands and blocked environments accurately.

### `pi` / `soclaas/qwen4:35b` (Qwen 4 35B A3B) - coding and research
- Try `medium` for a second perspective on coding or research. Local research trials covered Qwen 3.8, so Qwen 4's relative performance is still unverified.

### `codex` / `gpt-6.2-sol` - deep-code specialist
- **Best for:** Hard bugs, concurrency/race conditions, and complex architecture (`reasoningEffort: "medium"`, escalate to `"high"` on hard bugs).
- **Nuance:** Slowest and heaviest option in the OpenAI lineup; avoid spending it on scouting, mechanical edits, or routine verification where Astra or GLM match accuracy at much lower latency.

## Selection guidelines

- **Match thinking effort to ambiguity:** Use `low` for bounded recon, verification, and mechanical work; `medium` for static review, research synthesis, and standard complex coding; reserve `high` for genuinely hard bugs or subtle concurrency.
- **Cross-family review:** Prefer a different model family from the implementer for blind or adversarial reviews so shared blind spots do not mask bugs.
- **Quota awareness:** SoCLaaS models use zero OpenAI/Antigravity quota (check live SoCLaaS limits via `/api-key/budget` or `soclaas` CLI).
- **No silent swaps:** Do not switch away from a user-requested model or provider silently; if unavailable, report it and ask before substituting.
- **Provenance:** Record `model_id` alongside research notes and experiment logs when mixing model families.
