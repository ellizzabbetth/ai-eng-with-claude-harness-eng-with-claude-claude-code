---
# TODO: Write the YAML frontmatter for this skill. It must include:
#
#   name: deploy-check
#   description: (one line naming what the skill does)
#   context: fork                    ← runs in a forked sub-agent (the key piece)
#   argument-hint: "..."             ← QUOTE any value containing a colon. Unquoted
#                                      `argument-hint: <foo: bar>` parses as a NESTED
#                                      MAPPING and breaks frontmatter loading.
#   allowed-tools: a READ-ONLY allowlist (Read, Grep, Glob, granular Bash sub-commands
#                  like Bash(git status:*) and Bash(gh pr view:*) — no Edit, Write,
#                  NotebookEdit, or unrestricted Bash).
#
# A note on schema drift: the current Claude Code IDE LSP (2026-05) may not list
# `context` or `allowed-tools` in its skill-frontmatter completions. That's the LSP
# lagging the product spec, not a problem with your file — see Troubleshooting in
# the exercise instructions.
name: deploy-check
description: Run the team's read-only pre-deployment checklist and return a pass/fail summary
context: fork
argument-hint: "[target-branch] (defaults to main)"
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash(git status:*)
  - Bash(git diff:*)
  - Bash(git log:*)
  - Bash(gh pr view:*)
  - Bash(gh pr checks:*)
---

# /deploy-check

Runs the team's pre-deployment validation checklist against the current working tree and the branch you're about to ship. Read-only by design — this skill never modifies files, never pushes, never deploys. It returns a single structured summary so the calling session can decide whether to proceed.

## Why this is a skill (not a CLAUDE.md addition)

<!--
TODO: Write a 2-3 line decision rubric explaining why /deploy-check is a SKILL
      rather than always-loaded CLAUDE.md guidance.

      The contrast you must convey:
        - Skill: on-demand, forked, task-specific. You only need it right before a
          deploy. It produces verbose intermediate output (file enumeration, diff
          parsing, check execution traces) that has no value once the summary is
          known.
        - CLAUDE.md: always-loaded, universal. Conventions that need to be present
          in every session (e.g. "tests are co-located", "throw ApiError for
          validation failures") belong here.

      Without this contrast, teammates default to dumping everything into CLAUDE.md
      and end up with a 600-line monolith that wastes context on every session.

      Rule-of-thumb summary at the end: on-demand / forked / task-specific → skill;
      always-loaded / universal → CLAUDE.md.
-->

This is a skill because it is on-demand, forked and task-specific: you only need it right before a deploy, and it produces verbose intermediate output that has no value once the summary is known. CLAUDE.md is for always-loaded, universal conventions that must be present in every session. Rule of thumb: on-demand / forked / task-specific goes in a skill; always-loaded / universal goes in CLAUDE.md.

## Why `context: fork`

<!--
TODO: Write the rationale paragraph for `context: fork`. It MUST do two things:

  (a) Explicitly state that the goal is to keep verbose intermediate output OUT OF
      THE MAIN SESSION / conversation. A deploy check walks the working tree,
      inspects diffs, and runs several enumeration passes — none of that has any
      value to the calling session once we know whether to ship. Only the
      structured summary should return to the main conversation.

  (b) Note that `context: fork` is a Claude Code PRODUCT FEATURE operating at the
      skill-invocation layer, conceptually analogous to the *Branching Reality*
      pattern: establish a shared starting point, then branch into isolated
      explorations whose working output never flows back into the parent.
      Session-level forking (`fork_session`) applies the same pattern to a whole
      session. Name the pattern so a reader who knows session forking can map the
      mental model.
-->

The goal of `context: fork` is to keep verbose intermediate output out of the main session. A deploy check walks the working tree, inspects diffs and runs several enumeration passes, and none of that helps the calling conversation once we know whether to ship. Only the structured summary returns to the main conversation. `context: fork` is a Claude Code product feature at the skill-invocation layer, conceptually analogous to the Branching Reality pattern: establish a shared starting point, then branch into an isolated exploration whose working output never flows back into the parent. Session-level forking (`fork_session`) applies the same pattern to a whole session.

## Checks

Run all three. Each check produces a pass-or-fail verdict; if any fails, the overall summary is **fail**.

<!--
TODO: Write at least THREE pre-deployment checks. For each check, declare:

  - Detect: the exact command(s) or signal(s) that determine whether the
            condition holds.
  - Pass:   what a passing result looks like.
  - Fail:   what a failing result looks like, including what to surface in the
            verdict-summary so the author can act on it.

Suggested checks (you may substitute equivalents if your team's deploy
shape needs different ones):

  1. Uncommitted changes — `git status --porcelain` returns empty.
  2. Migrations up-to-date with code — every new repository import in the diff
     since the target branch is backed by a migration file in the same branch.
  3. CI checks green on the open PR — `gh pr view --json statusCheckRollup`
     reports all required checks as SUCCESS.
-->

### Uncommitted changes

- **Detect:** run `git status --porcelain`.
- **Pass:** the output is empty.
- **Fail:** any output. Surface the list of changed file paths (paths only) in the verdict detail.

### Migrations up-to-date with code

- **Detect:** run `git diff <target-branch>...HEAD --name-only` and check that every new repository import under `src/db/` has a migration file added in the same branch.
- **Pass:** every new repository import is backed by a migration file in the branch.
- **Fail:** a new repository import has no matching migration. Surface the import path and the missing migration.

### CI checks green on the open PR

- **Detect:** run `gh pr view --json statusCheckRollup`.
- **Pass:** all required checks report SUCCESS.
- **Fail:** any required check is not SUCCESS. Surface the check names and their states.

## Output format

Return exactly this shape to the main session:

```
verdict: pass | fail
checks:
  - name: <check-name>
    status: pass | fail
    detail: <one line or empty>
```

Do not include the raw `git status`, raw diff hunks, or full check logs in the returned summary — those stay in the fork. If the author wants to investigate a failed check, they can re-invoke the skill targeting that single check or run the underlying command themselves.

## Personalization

<!--
TODO: Add a short note explaining that this skill is project-scoped
      (`.claude/skills/deploy-check/`) so the whole team gets the same checks.
      Mention that a teammate who wants a stricter personal variant — say, one
      that additionally fails when the diff exceeds 500 lines without a long
      enough PR description — can create a parallel skill at
      `~/.claude/skills/deploy-check-strict/` with a different name. Their
      variant will not be committed to the repo and will not affect teammates.
-->

This skill is project-scoped (`.claude/skills/deploy-check/`), so the whole team gets the same checks. A teammate who wants a stricter personal variant, for example one that also fails when the diff exceeds 500 lines without a long enough PR description, can create a parallel skill at `~/.claude/skills/deploy-check-strict/` with a different name. Their variant is not committed to the repo and does not affect teammates.

## What this skill deliberately does not do

- It never pushes, deploys, or runs migrations. The `allowed-tools` allowlist is read-only by construction; even if a future maintainer adds `Write` here, the team's `/review` command should catch the change.
- It does not run the test suite. Tests have their own pre-merge gate in CI; duplicating that here would slow every deploy check without adding signal.
- It does not check for secrets in code. That's the job of the `gitleaks` pre-commit hook, which fails the commit, not the deploy.
