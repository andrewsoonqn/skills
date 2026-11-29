---
name: matt-implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets.

Follow the testing policy in AGENTS.md. Use /matt-tdd when the user explicitly requests test-first development. Verify the requested behavior through the relevant public interfaces.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, use /matt-code-review to review the work.

Commit your work to the current branch.
