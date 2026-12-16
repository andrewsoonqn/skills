---
name: wrap-up
description: Have a fresh agent audit the session for outstanding work before closing.
disable-model-invocation: true
---

Have a fresh agent independently scan the raw conversation transcript from the start of this session through the wrap-up request. Give it access to the original messages and relevant tool outputs, without priming it with your conclusions. Keep the audit read-only.

Ask the agent to identify unfinished requests, forgotten commitments, unresolved decisions, temporary workarounds, and anything claimed complete without verification. Account for later corrections, superseded requests, and intentionally dropped work.

Cross-check the findings against actual evidence. Distinguish outstanding work from optional improvements. If independent review or transcript coverage is incomplete, disclose the gap and limit the conclusion accordingly.

Report what remains, what you recommend addressing before closing, and whether we're safe to wrap up. Don't implement follow-ups or close the session as part of the audit.
