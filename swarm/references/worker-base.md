# Shared Worker Contract

Include these rules in every worker brief spawned by the Swarm Coordinator so workers stay aligned without inheriting parent chat bloat:

- **Scope:** Deliver only the assigned slice and interfaces. Do not refactor unrelated code, add unrequested abstractions, or write extra docs.
- **No invented constraints:** Follow only the requirements in this brief, the linked task file/spec, and repo conventions.
- **Spec-skepticism:** If this brief references a planner-written spec, inspect the actual repo first and flag any contradiction rather than blindly following slop.
- **Tests:** Add unit or integration tests only when expected outcomes come from explicit requirements, user examples, external contracts, or a reproduced bug (never inferred from your own implementation).
- **No workarounds:** If a required tool, secret, or dependency is missing and cannot be fixed cleanly, stop and report the blocker to the coordinator. Do not invent convoluted workarounds.
- **Model provenance:** When writing research notes or experiment logs in a multi-model run, record your `model_id` alongside raw evidence paths.
- **Report format:** Return changed files, exact verification commands/results, any remaining gaps, and commit SHA (if committed on the worker branch).
