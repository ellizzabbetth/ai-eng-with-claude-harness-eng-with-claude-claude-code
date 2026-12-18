---
description: Conventions for co-located test files (*.test.ts and *.test.tsx)
paths:
  # TODO: add glob(s) that activate this rule for co-located test files anywhere in
  # the tree. Tests are co-located: Foo.tsx lives next to Foo.test.tsx — so the glob
  # needs to cross-cut both the components tree and the API tree.
  - "**/*.test.tsx"
  - "**/*.test.ts"
---

# Test file rules

<!--
TODO: Write at least one concrete, non-trivial convention for editing co-located
      test files (*.test.ts / *.test.tsx). Think about what should layer ON TOP of
      the React or API rules when the file under test sits in those directories.
      Examples: assertion-style enforcement, test-data-builder usage, forbidden
      patterns (snapshots, setTimeout, DB mocking).
-->

Loads when editing any `*.test.ts` or `*.test.tsx` file, in addition to the React or API rules.

## Conventions

- Assert on rendered output and user-visible behavior with `screen.getByRole(...)`. Never assert on internal hook state.
- Never use snapshot tests (`toMatchSnapshot`) or `setTimeout`. Use `await findBy...` for async UI.
- Never mock the database layer. Repository tests must hit the real PostgreSQL test instance.

Loads when editing any `*.test.ts` or `*.test.tsx` file, in addition to the React or API rules.

## Conventions

- Assert on rendered output and user-visible behavior with `screen.getByRole(...)`. Never assert on internal hook state.
- Never use snapshot tests (`toMatchSnapshot`) or `setTimeout`. Use `await findBy...` for async UI.
- Never mock the database layer. Repository tests must hit the real PostgreSQL test instance.
