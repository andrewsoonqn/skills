---
name: resume
description: Reconstruct the task from the raw transcript and continue from the requested point.
disable-model-invocation: true
---

Resume from the referenced response. If no point is specified, use the last turn before this invocation in the current conversation.

Retrieve the raw conversation transcript and load it back into your context window. Read the original messages and relevant tool outputs from the start of the task through that point. Page through as necessary and expand truncated entries. In T3, use the activity view of `t3_thread_read` to include tool outputs.

Reconstruct the task from the primary source. Do not rely on your existing context window, summaries, or recollection. If a gap prevents reliable continuation, identify the missing material and ask for it.

Preserve relevant corrections and constraints introduced after that point. Account for later completed work and set aside unrelated tangents.

Then continue the original task from where we left off, without repeating completed work or assuming unverified actions succeeded. Check uncertain outcomes before retrying actions that could have taken effect.
