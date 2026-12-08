---
name: writing-tests
description: Spec-enforcing test bar and anti-patterns. Use when writing, editing, or reviewing automated tests.
---

# Writing Tests (Test Quality Bar)

Load this skill whenever writing, editing, removing, or reviewing automated tests. For non-deterministic LLM apps, agents, or skills, use `llm-evals` instead.

## Spec-enforcing requirement

New unit or integration tests earn their keep only when their expected outcomes come from:

1. An explicit requirement in the user brief, handoff, issue, or spec.
2. A user-provided example.
3. An external contract (API schema, protocol, wire format, or persisted state).
4. A reproduced bug.

Flag or avoid any new test whose expected outcome is inferred from the implementation rather than one of those four sources. Also avoid shared unsupported assumptions between implementation and tests (for example, the spec says "retry failed requests" and both code and tests hardcode exactly three retries).

## Patterns to avoid or flag

- **Tautological test**: Recomputes the expected value using the same logic as the code under test, or asserts that a mock returns what the test configured it to return. -> Replace with a fixed spec-derived expectation at a real boundary, or delete the test.
- **Implementation-coupled test**: Mocks internal collaborators, calls private methods, or asserts internal call order or side channels (such as querying internal storage instead of the public interface) so the test breaks on a behavior-preserving refactor. -> Test through the public seam, or delete if a higher-level test already covers the behavior.
- **Redundant test**: Duplicates assertions already enforced by a retained production-boundary test (for example, a fake-repository test repeating a passing real-boundary test with no additional edge case). -> Delete the duplicate and cite the retained counterpart.

## Patterns to keep

- Negative and error-path tests (invalid input, missing auth, disallowed origins, timeout handling).
- Security and ownership boundary checks.
- Concurrency, race, and idempotency regressions.
- Reproduced-bug regressions that fail before the fix and pass after it.
