---
description: Conventions for Node.js API handlers under src/api/
paths:
  # TODO: add glob(s) that activate this rule when Claude edits files under src/api/
  - "src/api/**/*"
---

# API handler rules

<!--
TODO: Write at least one concrete, non-trivial convention for editing files under
      src/api/. Pull from `.claude/standards/api.md` (already complete) for context,
      but write something more specific than the standard — a rule that ONLY fires
      when editing API handler files. For example: handler signature shape, error-type
      enforcement, or repository-import boundaries.
-->

Loads when editing any file under `src/api/`.

## Handlers

- Handlers are `async` functions that return `{ status, body }`. Never write to the response object directly.
- Throw `ApiError(status, code, message)` for expected failures. Never `throw new Error(...)` in handler code.
- Import data access only from `src/db/` repository modules. Never import `pg` or `src/db/pool.ts` directly in a handler.

Loads when editing any file under `src/api/`.

## Handlers

- Handlers are `async` functions that return `{ status, body }`. Never write to the response object directly.
- Throw `ApiError(status, code, message)` for expected failures. Never `throw new Error(...)` in handler code.
- Import data access only from `src/db/` repository modules. Never import `pg` or `src/db/pool.ts` directly in a handler.
