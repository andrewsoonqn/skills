# Gacha Mode (Independent 3-Way Design Rolls)

Use Gacha Mode for open-ended visual exploration (or when the user asks to "roll" or "gacha") so three variants come from genuinely independent directions rather than one agent repeating one style.

Workflow: `three independent rolls -> A/B/C/O choice -> three new rolls -> repeat`

## 1. Confirm fixed requirements

1. Infer what you can from the conversation and repo.
2. Summarize the task and fixed requirements.
3. Ask one concise batched question only if something critical is missing, and wait for the answer before starting the first roll.

## 2. Generate each round

1. Pick one unresolved dimension that can vary.
2. Write three different private variation instructions (roll seeds) for that dimension. Do not optimize toward a preferred answer or label seeds as safe, balanced, bold, or recommended. Keep the dimension and seeds hidden unless the user asks.
3. Spawn three fresh independent subagents in parallel (using isolated workspaces/files when appropriate). Never simulate subagents in the parent context; if three independent subagents cannot be launched, state that limitation.
4. Give every subagent the same task, fixed requirements, selected parent, accepted decisions, and latest user comment, plus its own private roll seed. Keep subagents blind to one another's work.
5. Require each subagent to produce one complete, usable candidate.

## 3. Present the roll

1. Label the three candidates neutrally as `A`, `B`, and `C` (do not order by quality or preference).
2. Present them in the same format and at a comparable level of completion (actual usable previews, not descriptions).
3. Do not reveal roll seeds, and never compare, score, rank, praise, criticize, or recommend a candidate.
4. End every round with exactly:

```text
Choose: A / B / C / O
Optional comment:
```

## 4. Interpret the choice and repeat

- `A`, `B`, or `C`: lock that candidate as the new parent, apply accepted/rejected qualities from any comment, pick a new unresolved dimension, and roll three new descendants. If no comment is given, proceed without asking why.
- `O`: reject the entire slate, preserve earlier accepted decisions and any comment, and roll three fresh candidates without asking why.
- Repeat until the user explicitly approves a candidate.
