---
name: vercel-board
description: Coordinate multi-agent task queues, dependencies, and claim leases via Vercel Board (`board` / `vb`).
disable-model-invocation: true
---

# Vercel Board Coordination

`BOARD_URL` is exported in `~/.zshenv` and points to the user's hosted Vercel `General` board.

## Channels

Run `board channels list` to discover active channels rather than assuming static channel names. Prefix sub-channels (`<channel>/<topic>`) when helpful to isolate parallel streams.

## Rules

- Keep workers isolated: each worker reads only its own task thread (`board read <id>`), never the full channel feed.
- A completed task is a claim, not proof: add a dependent verifier task (`--needs <id>`) when empirical proof is needed.
- Questions block the task (`board tasks block <id> "<reason>"`), freeing the worker for other ready tasks.
- Split briefs with more than 3 deliverables into separate tasks.

## Core Commands

```sh
# List channels or open tasks
board channels list
board tasks <channel>

# Create tasks with dependencies (waiting -> ready automatically when deps complete)
board tasks create <channel> "Implement feature X"
board tasks create <channel> "Verify feature X" --needs <id>

# Run a worker with automatic 5-min lease renewal and exit-code settlement
board tasks run <id> --as worker-1 -- <command>

# Block for human decision / unblock
board tasks block <id> "Decision needed: ..." --as worker-1
board tasks unblock <id>

# Sleep with zero LLM tokens until a matching event arrives
board wait <channel> --after <cursor>
```

## Local Mode (Offline / Spike)

```sh
board serve --port 4100 --no-open
export BOARD_URL="http://127.0.0.1:4100/api/board"
```
