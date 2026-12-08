---
name: pick-model
description: Default model, provider, and effort roster by delegation role (scout, researcher, reviewer, verifier, deep-code). Use when choosing a model or provider for a subagent or delegated task.
---

# Pick Model (Delegation Roster)

Default role-to-model picks for delegated tasks and subagents. Per-session overrides in the user's prompt or session task file always take precedence (for example, when using a specific provider's weekly quota).

## Default Roster

| Role | Use for | Provider / Model | Effort |
| --- | --- | --- | --- |
| `scout` / `researcher` | Fast repo search, docs, web research | `pi` / `openai-codex/gpt-6.2-astra` | `thinking: "low"` |
| `researcher` (parallel lane) | Broader or non-English external sources | `pi` / `soclaas/qwen3.8:27b` | `thinking: "medium"` |
| `reviewer` | Read-only static diff, spec adherence, blind review | `pi` / `openai-codex/gpt-6.2-astra` (or cross-family `pi` / `soclaas/x-test-2`) | `thinking: "medium"` |
| `verifier` | Executable build, test, and runtime proof | `pi` / `soclaas/x-test-1` | `thinking: "low"` |
| `deep-code` | Hard bugs, concurrency, architecture | `pi` / `openai-codex/gpt-6.2-sol` | `thinking: "medium"` (`"high"` on hard bugs) |

## Rules

- Prefer cross-family models for adversarial or blind reviews when available so shared model blind spots do not mask bugs.
- Do not switch away from a user-requested model or provider silently; if unavailable, report it and ask before substituting.
- When mixing model families in a repo, record `model_id` alongside research notes and experiment logs.
