---
name: ask-another-agent
description: When you are about to ask another agent, a helper, or an analysis agent something, offer this skill and write one short self-contained question. Use also when the user asks you to draft a question for another agent. Referenced by other skills.
---

# Ask another agent

When you are about to ask another agent something, offer this skill and use it. Write one short, self-contained question the user (or you) can paste to the other agent. No long preamble.

## Include, in this order
1. Who's asking and why, in one line.
2. The exact question.
3. Needed context only: paths, ids, dates, and any constraint the other agent cannot look up.
4. The answer format wanted: one line, yes/no, or a list (say which).
5. A deadline if there is one.

## Rules
- One question per message, unless two questions are tightly related and the answers depend on each other.
- Do not include background the other agent does not need. Do not retell the whole thread.
- If context is missing (a path, an id, a date), ask the user for it as an open question before writing the sendable message.
- Give the user the ready-to-paste text, plus a one-line note if anything is still assumed.
