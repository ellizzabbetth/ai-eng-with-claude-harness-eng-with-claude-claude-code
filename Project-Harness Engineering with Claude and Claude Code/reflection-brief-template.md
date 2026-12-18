# Reflection Brief — Harness Engineering Capstone

**Name:** Not provided
**Date:** 2026-12-18


## Environment

- **Model(s):** System 1 and System 2 used `claude-haiku-5-5`. System 3 was a local configuration validator and did not require a model call. System 4 used a recorded-response run; its model ID is not established by the saved evidence. Evidence: `system1/summary.md`, `system2/budget.json`, `system3/validator.txt`, `system4/shift-output.txt`.
- **OS / Python:** The saved test headers identify Linux (`Linux-6.6.97+-x86_64-with-glibc2.36`) and Python 3.13.0. Saved logs identify pytest 8.4.2 for Systems 1, 3, and 4; System 2's saved test output records 30 passing tests. These ran in the shared Vocareum environment, not four independently documented virtual environments. Evidence: `system1/tests.txt` through `system4/tests.txt`.
- **Approx. API spend:** System 1 reported $0.0216; The only directly recorded dollar estimate is System 1's $0.0216. System 2 records compression token usage, not a dollar total. System 3 is a local validator, and System 4 used a recorded response. A combined API-spend figure cannot be substantiated from the saved artifacts. Evidence: `system1/summary.md`, `system2/budget.json`, `system3/validator.txt`, `system4/shift-output.txt`.

---

## Part 1 — Per-system

### System 1 — Agentic loop

**1. Loop control.**

For `claim_06_low_confidence_escalation`, the sequence was `tool_use`, `tool_use`, `tool_use`, `tool_use`, `end_turn`. The calls were policy lookup; four fact-recording calls; clarification; and human escalation. The fifth turn ended without another tool call. The escalation records confidence 0.4 and unresolved candidate types `auto`, `property_damage`, and `liability`. In `system1/loop.py`, the `run()` function (starting at line 46) contains the loop: it continues after `tool_use`, returns on `end_turn`, and raises an error for unexpected stop reasons. The API stop reason—not a fixed turn counter—controls the loop. Evidence: `system1/trace.jsonl`, `system1/loop.py`.

**2. Anti-pattern.**

One checked anti-pattern is `test_no_integer_literal_iteration_cap_in_loop`. The tests also include `test_stop_reason_is_loop_control` and `test_no_string_membership_against_text_in_loop`. A fixed integer turn cap could terminate a valid tool-use sequence before the model produces its final response; it would make turn count, rather than the API's `stop_reason`, the primary control signal. The implementation instead continues on `tool_use` and returns on `end_turn`. Evidence: `system1/test_antipatterns.py`, `system1/loop.py`.

**3. Tool design.**

Two tools that address an unresolved-claim situation at different stages are `request_clarification` and `escalate_to_human`. `request_clarification` is described as: “Ask the claimant ONE clarifying question to disambiguate the claim type or fill a critical missing fact. Use only when the claim type is genuinely ambiguous between two or more types. Returns the claimant's reply, or the literal string NO_RESPONSE if the claimant cannot answer.” `escalate_to_human` is described as: “TERMINAL TOOL. Escalate this claim to a human reviewer when classification confidence is below 0.6 even after clarification, or when the claim cannot be routed safely (multiple plausible types, missing critical facts the claimant cannot supply, policy disputes). Call this exactly once.” Clarification gathers missing information; escalation ends automated handling when the claim remains unsafe to route. A tested missing-policy error has `is_error: true`, `error_category: "permanent"`, `is_retryable: false`, and a message stating that the policy ID was not found. Those fields distinguish an error from a successful result and show that retrying the same invalid ID is not useful. Evidence: `system1/tools.py`, `system1/test_tools.py`.

**4. Your numbers.**

Run `20261218_105109` processed 8 claims: 7 routed and 1 escalated, with total cost $0.0216. `claim_03_water_damage` routed to `property_damage` with medium severity in 5 turns, asked one clarification, and had an estimated cost of $0.0034. This matches the README's expected behavior that claim 03 routes after clarification. In the same run, `claim_05_auto_collision` routed in 5 turns with zero clarifications and an estimated cost of $0.0027, matching the README's no-clarification example. The difference reflects the actual claim inputs and whether ambiguity required a question, rather than a mandatory fixed sequence. Evidence: `system1/summary.md`, `system1/trace.jsonl`, `system1/README.md`. Compare that claim with the README sample and explain the difference using the actual inputs/tool sequence.

### System 2 — Context strategy

**5. The reduction.**

In run `20261218-105257`, the baseline was 52,347 tokens and the assembled context was 22,771 tokens, a 56.5% reduction. The largest section was `active`, at 21,374 tokens. It accounts for most of the 22,771-token assembled context and represents the unresolved current transaction. Preserving it verbatim avoids losing exact statuses, identifiers, and current-issue details while compressing older resolved material. Evidence: `system2/budget.json`. The active section must remain verbatim because it contains the current transaction's exact identifiers, statuses, and unresolved details; summarizing it risks changing or conflating facts that determine the next action.

**6. Summarize vs preserve.**

The implementation summarizes resolved segments and preserves the active segment byte-exact. The budget reports `resolved_refund` at 607 tokens, `resolved_subscription` at 541 tokens, and `case_facts` at 270 tokens; the active segment is 21,374 tokens. The compressor only summarizes segments marked resolved and joins the active turns without rewriting them. Resolved history can be compressed, while active transactional state must retain exact details. Evidence: `system2/compressor.py`, `system2/case_facts.py`, `system2/budget.json`.

**7. Facts block.**

The control evaluation regressed on Q6. For Q6, the assembled evaluation passed and returned the exact token `payment_update_status: in_progress` (13 output tokens). The control evaluation failed and answered that the payment-update status was unknown, incorrectly noting only the separate subscription status `cancelled_with_prorated_refund` (244 output tokens). This shows that broad conversational context did not reliably retain a precise fact across simultaneous issues, while the structured case-facts block preserved it. Evaluation must test factual distinctions between issues, not just broad topic recall. Evidence: `system2/eval.jsonl`, `system2/eval_control.jsonl`.

### System 3 — Claude Code config

**8. Path-scoped rules.**

The React rule uses this path-scoped frontmatter:

```yaml
---
description: Conventions for React components and pages
paths:
  - "src/components/**/*"
  - "src/pages/**/*"
---
```
These patterns apply the rule to matching files anywhere under the specified component and page trees, rather than relying on a `CLAUDE.md` placed in one directory and inherited only by descendants. Evidence: `system3/.claude/rules/react.md`.

**9. Forked skill.**

The skill frontmatter includes:

```yaml
context: fork
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash(git status:*)
  - Bash(git diff:*)
  - Bash(git log:*)
  - Bash(git rev-parse:*)
  - Bash(git ls-files:*)
  - Bash(gh pr view:*)
  - Bash(gh pr checks:*)
```
`context: fork` runs the check in an isolated sub-agent context, keeping verbose discovery output out of the main conversation. The allowlist limits the skill to inspection and read-only checks; it does not grant file modification, pushing, or deployment commands. Without these boundaries, the check could clutter the main context or gain broader tool access than the task requires. Evidence: `system3/.claude/skills/deploy-check/SKILL.md`.

**10. Scope.**

The validator was run from the solution directory and returned `OK`; it did not enumerate individual paths. The configuration documentation identifies `./CLAUDE.md` and `./.claude/rules/react.md` as project-level configuration examples, and `~/.claude/CLAUDE.md` and `~/.claude/skills/` as user-level locations. The project files are shared with the repository; the home-directory files are personal user configuration. Evidence: `system3/validator.txt`, `system3/CLAUDE.md`, `system3/.claude/rules/react.md`, `system3/.claude/skills/deploy-check/SKILL.md`.

### System 4 — Orchestration

**11. Push work down.**

The shift selected 17 of 40 defects, and the resulting hot state was 965 bytes. The warm-tier query is `defects_since()`, using `SELECT * FROM defects WHERE ts > ? ORDER BY ts DESC LIMIT ?`. It returned 17 defects after the timestamp filter from 40 total records in the warm database; the limit was 50, so it did not reduce the 17 further. The query plan used the `idx_defects_ts` index. Filtering before model-context construction reduces irrelevant records and avoids loading the full warm database into the prompt. Evidence: `system4/warm.py`, `system4/shift-output.txt`, `system4/tests.txt`.

**12. Crash recovery.**

The recovery threshold is `STALE_RESUME_THRESHOLD_MINUTES = 30`. An empty or complete manifest starts fresh; an incomplete manifest resumes when its last step is no more than 30 minutes old, while an incomplete manifest older than 30 minutes starts fresh. A fresh run with an injected summary is safer when the checkpoint is stale or may reflect partial, outdated work that should not be continued as if it were current. Evidence: `system4/recovery.py`, `system4/tests.txt`.

**13. Small state.**

My `hot_state.json` measured 965 bytes. Keeping persistent state compact matters for a process that runs indefinitely across shifts: it bounds the amount of data that must be read, updated, validated, and carried forward. A small state also discourages accumulating stale detail that belongs in the warm database or historical records. The state retains recent defect identifiers, the current shift summary, active alerts, and threshold statuses rather than copying the full defect history. Evidence: `system4/hot_state.json`, `system4/shift-output.txt`.

---

## Part 2 — Synthesis

**14. Three layers.**

- **Model:** `system1/system_prompt.py` defines the claim-handling instructions and delegates contextual judgment—such as interpreting claim facts, deciding whether clarification is needed, and recognizing when safe routing is not possible—to the model.
- **Harness:** `system1/loop.py` controls the API interaction loop using `stop_reason`, while `system1/tools.py` defines the available tool contracts and terminal actions. These deterministic components control which operations can be invoked and when the loop continues or stops.
- **Orchestration:** `system4/pipeline.py`, `system4/state.py`, `system4/recovery.py`, and `system4/warm.py` coordinate shift processing, persistent hot state, recovery after interruption, and retrieval of relevant warm-tier records across runs.

**15. Deterministic vs prompt.**

An enforced behavior is the atomic hot-state write in `system4/state.py`, exercised by `test_hotstate_atomic_write` in `system4/tests.txt`. Atomic replacement protects persistent state from being left partially written if a process is interrupted. A prompt-guided behavior is the claims agent's instruction to clarify genuinely ambiguous claim types and escalate when confidence remains below 0.6 or safe routing is not possible; this guidance is in `system1/system_prompt.py`. Deterministic controls are appropriate for invariants such as file integrity and tool permissions; prompts are appropriate for judgment that depends on claim facts and context. Evidence: `system4/state.py`, `system4/tests.txt`, `system1/system_prompt.py`.

**16. Context, two faces.**

System 2 reduced 52,347 to 22,771 tokens (56.5%), while System 4 retained a 965-byte `hot_state.json` and selected 17 of 40 defects. Both systems apply the same information-selection principle: preserve information needed for the current decision and avoid carrying irrelevant history forward. System 2 performs intra-session context assembly by compressing resolved conversation segments while preserving active transactional details for the current model interaction. System 4 performs cross-session persistence by retaining a compact state between shifts and retrieving relevant historical records from the warm database when needed. System 2's Q6 comparison also shows why compression must preserve exact structured facts rather than relying only on narrative summaries. Evidence: `system2/budget.json`, `system2/eval.jsonl`, `system2/eval_control.jsonl`, `system4/hot_state.json`, `system4/shift-output.txt`.

**17. Reliability you can't see in one run.**

System 4 includes `test_two_forks_produce_independent_scratchpads`, which checks that separate forked workers keep their scratchpad writes independent rather than leaking one worker's findings into the other. The recovery tests also exercise the stale-checkpoint boundary: incomplete work at 30 minutes or less resumes, while work older than 30 minutes starts fresh. These tests cover isolation and restart behavior that a single successful shift would not establish. Evidence: `system4/tests.txt`, `system4/recovery.py`.

**18. Blast radius.**

In System 1, an incorrect automated claim classification could send a claim to the wrong handling path and affect the claim facts and routing decision for that claim. The harness constrains this through the tool schemas and terminal-tool rules: `route_to_adjuster` and `escalate_to_human` are terminal actions, each intended to be called once, and low-confidence or unsafe cases are escalated for human review. A real operational kill switch is to stop the worker process or revoke its API credentials; neither is implemented as an in-repository switch in this project. Routing an uncertain claim to a human is the implemented safety path. Evidence: `system1/tools.py`, `system1/system_prompt.py`, `system1/loop.py`.

---

## Part 3 — Honest assessment

**19. What broke.**

On the first System 3 validation attempt, the validator was invoked from the wrong working directory, so it could not resolve the expected project configuration paths. The fix was to change into the System 3 solution directory before running `python -m ecommerce_team_config .`; the corrected run returned `OK`, and the test suite passed 35 tests. The original terminal error was not retained as a separate evidence file, so I am not quoting an exact error message. Evidence: `system3/validator.txt`, `system3/tests.txt`.

**20. What you'd change.**

I would add a provenance-aware memory layer that separates compact narrative summaries from authoritative structured facts. Each important fact would retain its entity, status, source, and whether it is still active or resolved. The system could summarize older conversational history, but it would preserve exact structured fields for active issues and prevent facts belonging to different issues from being merged.

This is motivated by System 2's Q6 control regression: the payment-method update's `in_progress` status was not recoverable from the control context, which instead surfaced a status belonging to the resolved subscription issue. System 4 demonstrates the complementary value of compact persistent state: its 965-byte hot state retained operationally important information while the SQL query selected 17 relevant defects from 40 records.

I would combine these ideas by keeping a small, durable, structured state for active facts and using summaries for older narrative context. I would test this with multiple simultaneous issues, similar field names, status changes, and restart/recovery scenarios to verify that exact facts survive compression and persistence. Evidence: `system2/eval.jsonl`, `system2/eval_control.jsonl`, `system4/hot_state.json`, and `system4/shift-output.txt`.

---

## Evidence inventory

- **System 1 — Claims intake:** `system1/summary.md`, `system1/trace.jsonl`, `system1/loop.py`, `system1/tools.py`, `system1/system_prompt.py`, `system1/test_antipatterns.py`, `system1/test_tools.py`, `system1/tests.txt`.
- **System 2 — Retail context:** `system2/budget.json`, `system2/eval.jsonl`, `system2/eval_control.jsonl`, `system2/compressor.py`, `system2/case_facts.py`, `system2/tests.txt`.
- **System 3 — Claude Code configuration:** `system3/validator.txt`, `system3/tests.txt`, `system3/CLAUDE.md`, `system3/.claude/rules/react.md`, `system3/.claude/rules/api.md`, `system3/.claude/rules/tests.md`, `system3/.claude/commands/review.md`, `system3/.claude/skills/deploy-check/SKILL.md`, and the files under `system3/.claude/standards/`.
- **System 4 — Shift monitoring:** `system4/hot_state.json`, `system4/shift-output.txt`, `system4/tests.txt`, `system4/pipeline.py`, `system4/recovery.py`, `system4/state.py`, `system4/warm.py`.

## Completion checklist

- [ ] Replaced every `[VERIFY / INSERT ...]` marker with evidence and my own interpretation.
- [ ] Checked every path and run ID against files that exist.
- [ ] Compared `eval.jsonl` with `eval_control.jsonl` by question ID.
- [ ] Confirmed the exact stop-reason sequence and one claim's turn count/cost.
- [ ] Confirmed the exact glob, skill frontmatter, validator scope, SQL query, and recovery threshold.
- [ ] Copied the completed brief to `evidence/reflection-brief.md`.
