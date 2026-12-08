# Skill mechanics

The skill-specific branch of [`authoring-skills`](SKILL.md): what changes when the document is a skill (frontmatter, the invocation choice, and router skills). Everything else about writing it is the universal reference in `SKILL.md`.

## Invocation

Two choices, trading the two loads:

- A **model-invoked** skill keeps a `description`, so the agent can fire it autonomously, and other skills can reach it. You can still type its name: model-invocation always _includes_ user reach; a description only ever adds agent discovery, never removes the human's. The description is the skill's top-level context pointer, forced to stay loaded at all times: permanent context load in exchange for discoverability. A model-invoked skill whose content is all reference is also one home for shared reference: another skill can invoke it, so reference needed by several skills lives in one place. Mechanics: omit `disable-model-invocation`, and write a model-facing description carrying the trigger branches (the pointer-writing rules in `SKILL.md` apply in full).
- A **user-invoked** skill strips the description from the agent's reach: only the human typing its name can invoke it, and no other skill can. Zero context load, but it spends cognitive load: you are the index that must remember it exists. Mechanics: set `disable-model-invocation: true`; the `description` becomes human-facing: a one-line summary, trigger lists stripped.

Pick model-invocation only when the agent must reach the skill on its own, or another skill must. If it only ever fires by hand, make it user-invoked and pay no context load.

Shared reference that two user-invoked skills both need can live in neither: with no descriptions, neither can fire the other. Push it to a plain file outside the skill system: external reference any skill can point at.

## Splitting by invocation

The invocation cut of splitting (the sequence cut lives in `SKILL.md`): split off a model-invoked skill when you have a distinct leading word that should trigger it on its own (a trigger word you actually use in your prompts), or another skill must reach it. You pay context load for the new always-loaded description, so that independent reach has to be worth it.

## Router skills

When user-invoked skills multiply past what you can remember, that piled-up cognitive load is cured by a **router skill**: one user-invoked skill that names the others and when to reach for each, so the human has one skill to remember instead of many. It can only hint, never fire them: user-invoked skills have no description, so nothing but the human can reach them.

## When to create a skill

Create a skill only when it encodes a personal preference, local tool quirk, or workflow contract that differs from default model behavior, and either has come up two or more times or comes from a correction the user never wants repeated. Do not create skills for general best practices the model already follows. A one-off stays in the conversation.

Concrete events that should trigger proposing a skill (in `~/.agents/skills/.drafts/`) or a `MEMORY.md` bullet:
- First-time discovery of how to boot, seed, or log into a repo without an existing `run-app` skill.
- A user mid-session correction or explicit preference.
- Multi-step error recovery from an undocumented build, deploy, auth, or environment trap.
- The same multi-step workflow requested 2+ times across sessions.
- PR review feedback that states a reusable repo convention or pitfall.
- End of a completed PR or milestone when a reusable procedure emerged (stay quiet if none).

When a lesson can be enforced deterministically, write a lint, check, or script instead of skill prose. Always quote YAML `description` values that contain `: ` so strict parsers do not drop the skill.

## Skill body and supplementary files

- Keep `SKILL.md` focused on the core workflow, intent, and decision rules (aim for ~40-100 lines). Never underspecify just to keep `SKILL.md` short.
- Attach the intent or failure mode prevented to every constraint (for example, "cap review-fix loops at 1-2 rounds so agents do not spin on review nits") so the model generalizes with judgment instead of obeying literally.
- Put detailed specifications, templates, field schemas, edge-case tables, and worked examples into `references/<topic>.md` inside the skill folder, and link each from `SKILL.md` with a clear trigger.
- If the skill covers a domain that needs review (UI, optimization loops, demos, prose), add a sibling `REVIEW.md` inside the skill folder with the blank-context reviewer rubric so `code-review`, `swarm`, `walkthrough`, or the agent itself can find and run it with zero extra top-level skill descriptions.
- Put repeatable deterministic checks, wrappers, or helpers (e.g. validation scripts, AppleScript/CLI helpers) into `scripts/<name>` inside the skill folder instead of writing fragile inline commands or prose.
- Keep the skill generic: no assistant-specific trivia, private anecdotes, or one-repo-only steps unless the skill is explicitly repo-local.
- End with a short **Verify** list: the skill-level completion criterion. Before finishing any skill edit, run `ruby ~/.agents/skills/authoring-skills/scripts/check-skills.rb` to validate YAML frontmatter, folder-name match, descriptions, and relative links. For high-leverage skills or tricky model-invoked triggers, verify with a small before/after A/B check on held-out real prompts (not just the triggering example) rather than maintaining a permanent eval suite. A later agent can follow the skill without the original chat, the description fires when it should and stays quiet otherwise, and nothing in it is invented.
