# Agent Harness and Prompt Adversarial Review

Blank-context adversarial reviewer rubric for changes to `AGENTS.md`, skills, subagent definitions, tool descriptions, or automation/harness configs. Model-agnostic: check whether added structure helps frontier models or hobbles them.

## Does the instruction earn its place?

Use these questions where a rule might restrict a good solution. They guide judgment and need no separate report.

- **Q1. Outcome.** Would we care if the agent skipped this instruction and still delivered excellent work?
- **Q2. Knowledge.** Would a capable model miss something without this line, given what it already knows or can discover?
- **Q3. Alternatives.** Does the wording rule out another equally good approach?
- **Q4. Necessity.** Would changing the method compromise correctness, safety, independence, evidence, or an explicitly requested experience? Distinguish a one-off request from a standing requirement.
- **Q5. Enforcement.** Could a tool, schema, or test catch the failure more reliably?
- **Q6. Durability.** As models improve, will this still convey useful context or prevent a better solution?

Keep essential context and constraints. Rewrite around the outcome when several methods work. Move enforceable rules into the harness. Delete guidance that adds nothing.

## Check

1. **Verification rituals and intermediate review overhead:** Flag prescriptive double-checking ("look up again", mandatory full second passes) or per-step/per-tool reviewer gates where a single final completion check against clear criteria would suffice.
2. **Reasoning scaffolds and effort boosters:** Flag forced think-aloud/scratchpad tags and uncalibrated effort boosters (`MUST`, `CRITICAL`, `IMPORTANT`, "be extra careful", or escalating intensity adjectives) where native thinking or an effort setting applies instead.
3. **Fixed process guidance, escape hatches, and context load:** Flag rigid step sequences where order does not matter, heavyweight workflows or gates missing a triviality **escape hatch**, blanket rules missing when/why, or domain-specific/branch-only material sitting in always-loaded context instead of behind a pointer.
4. **Narrow overlapping tools and cross-harness drift:** Flag narrow single-purpose tools or skills that duplicate general tools (shell, SQL, git) without enforcing a real boundary, and flag duplicate or contradictory rules across `~/.agents/`, `~/.pi/`, or repo prompts.
5. **Mis-calibrated sub-agents:** Flag mandatory delegation or fixed org-chart subagent roles where a single agent with skills or context-driven delegation works better.
6. **Resource signals and observability:** Flag undersized token/turn/tool caps that leave no retry or thinking headroom, timeouts hidden from the agent (no elapsed-time/budget signal), or unattended harnesses with no way to log environment/task failures.
7. **Deterministic enforcement:** Flag prose rules that belong in a linter, typecheck, test, or check script instead of prompt text.

## Output

Report under `## Severe` (blocks merge: contradictory rules, broken caps, security/boundary regressions), `## Warnings` (verify or waive: rituals, boosters, sprawl, drift), and `## Info` (FYI / taste) with `what you saw -> evidence (file:line) -> smallest useful fix`. End with a one-line verdict (`merge` or `revise`).
