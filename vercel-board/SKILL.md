---
name: vercel-board
description: Coordinate multi-agent task queues, dependencies, claim leases, and human unblocking via Vercel Board (`board` / `vb`). Use only when the user explicitly asks to use the board or run a multi-task job on `t3code` or `agents`.
---

# Vercel Board Coordination

`BOARD_URL` is exported in `~/.zshenv` and points to Andrew's hosted Vercel `General` board.

## Channels

- `t3code`: T3 Code fork work and multi-agent feature builds.
- `agents`: Agent harness, evals, skills, and tooling work.
- Prefix sub-channels when helpful (for example `t3code/presets`, `agents/evals`).

## Rules

- Keep workers isolated: each worker reads only its own task thread (`board read <id>`), never the full channel feed.
- A completed task is a claim, not proof: add a dependent verifier task (`--needs <id>`) when empirical proof is needed.
- Questions block the task (`board tasks block <id> "<reason>"`), freeing the worker for other ready tasks.
- Split briefs with more than 3 deliverables into separate tasks.

## Core Commands

```sh
# List channels or open tasks
board channels list
board tasks t3code

# Create tasks with dependencies (waiting -> ready automatically when deps complete)
board tasks create t3code "Implement feature X"
board tasks create t3code "Verify feature X" --needs <id>

# Run a worker with automatic 5-min lease renewal and exit-code settlement
board tasks run <id> --as worker-1 -- <command>

# Block for human decision / unblock
board tasks block <id> "Decision needed: ..." --as worker-1
board tasks unblock <id>

# Sleep with zero LLM tokens until a matching event arrives
board wait t3code --after <cursor>
```

## Local Mode (Offline / Spike)

```sh
board serve --port 4100 --no-open
export BOARD_URL="http://127.0.0.1:4100/api/board"
```
