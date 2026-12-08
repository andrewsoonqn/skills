---
name: web-stack
description: Default backend and frontend stack choices for new web applications. Use when bootstrapping a new web app without an established stack.
---

# Web Development Stack

Defaults for new web applications. Preserve an existing project's established stack unless the task explicitly calls for changing it. Add a library only when the application actually has the concern it addresses.

## Frontend

For UI defaults (dark mode, desktop-first) and the default frontend stack, read [frontend-design/references/web-stack.md](../frontend-design/references/web-stack.md).

## Default Backend Stack

- Backend: Go with `net/http` and Chi.
- Relational data: PostgreSQL with pgx and sqlc, Goose for migrations.
- API contracts: OpenAPI with generated TypeScript types for HTTP JSON APIs.
- Observability: `log/slog` and OpenTelemetry.
- Backend testing: Go standard `testing` package, Testcontainers when real infrastructure is needed.
