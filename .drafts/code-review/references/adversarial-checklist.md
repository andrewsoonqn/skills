# Adversarial and Reliability Checklist

Load this reference during the Adversarial and Reliability pass. Focus on concrete bugs that break under real execution, concurrency, or hostile input rather than abstract style taxonomy.

## Async, concurrency, and lifecycle

- **Stale or orphaned async work**: Promises, timers, confirmation dialogs, or background jobs left dangling on reset, disconnect, navigation, or timeout.
- **Revived cancelled operations**: An in-flight request, WebSocket, WebRTC connection, or media stream that completes after `disconnect()` or a newer `connect()` and overwrites current state or leaks resources. Check for generation/attempt guards across every `await` boundary.
- **Event and IPC ordering**: Terminal or error events from a previous attempt arriving after a new attempt starts and tearing down the new attempt.
- **Commit and recovery ambiguity**: Cancellation or retry paths after an ambiguous DB commit or external write that revoke committed work or drop recovery tickets.
- **Worker wake and process death**: Polling removal, wake races, and activity hooks under failed requests or crashed workers.

## Fake success and error handling

- **Guessed success**: Tool calls, UI confirmations, or optimistic state transitions that report success before observing the real state change.
- **Silent fallback**: Swallowed exceptions, fallback branches that hide failures, or partial writes that leave state inconsistent.

## Boundaries, inputs, and security

- **Auth and origin boundaries**: Preflight/CORS checks, exact origin allowlists, method/header bounds, JWT/ownership checks, and cache headers on authenticated routes.
- **Secrets and tokens**: Long-lived keys, tokens, or credentials leaked into client bundles, API responses, logs, or error messages.
- **Bounds and pagination**: Missing caps on scans, pages, payload sizes, or request deadlines, and unvalidated cursors, off-origin links, or foreign IDs.
- **Nullable and partial data**: Deleted authors, missing profiles, empty collections, or schema mismatches at serialization boundaries.

## Repo landmines and scope

- **Documented traps**: Regressions against repo `AGENTS.md`, `CONVENTIONS.md`, or `LANDMINES` entries.
- **Unintended global blast radius**: Local fixes that change shared component behavior, global styles, or shared defaults beyond the requested scope.
