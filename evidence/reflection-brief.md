# Reflection Brief — Harness Engineering Capstone

**Name:** [Your name]
**Date:** 2026-12-18

Replace every `[VERIFY / INSERT ...]` marker with the exact evidence identified by the clue. Keep the interpretation in your own words. Every answer must cite an artifact from your own run.

## Environment

- **Model(s):** [VERIFY / INSERT exact model IDs; clue: run configuration, environment file, or trace metadata]
- **OS / Python:** [VERIFY / INSERT OS and Python version for each system; clue: `python --version`, `platform.platform()`, and each system's venv]
- **Approx. API spend:** System 1 reported $0.0216; [VERIFY / INSERT total spend across systems if available; clue: run summaries and cost/budget JSON]

---

## Part 1 — Per-system

### System 1 — Agentic loop

**1. Loop control.**

[VERIFY / INSERT exact `stop_reason` sequence from one trace. Clue: `runs/20261218_105109/traces/*.json`; inspect `spans`, events, or turn records. Identify the loop file/function and quote its continue/stop condition.]

**2. Anti-pattern.**

[VERIFY / INSERT one anti-pattern actually checked by `tests/test_antipatterns.py`. Clue: read the test name and assertion. Explain what would fail in this implementation if that pattern were used.]

**3. Tool design.**

[VERIFY / INSERT two real tools with overlapping inputs, their exact descriptions, and one structured error from a trace or test. Clue: `claims_intake/tools.py`, tool schemas, trace JSON, and `tests/test_tools.py`. Explain why the descriptions distinguish the tools and what fields in the structured error enable recovery.]

**4. Your numbers.**

Run `20261218_105109` processed 8 claims: 7 routed and 1 escalated, with total cost $0.0216. [VERIFY / INSERT one claim's exact turn count and cost; clue: `runs/20261218_105109/summary.md`, per-claim result, or trace metadata.] Compare that claim with the README sample and explain the difference using the actual inputs/tool sequence.

### System 2 — Context strategy

**5. The reduction.**

In run `20261218-105257`, the baseline was 52,347 tokens and the assembled context was 22,771 tokens, a 56.5% reduction. [VERIFY / INSERT largest assembled section and its exact token count; clue: `budget.json` section breakdown.] Explain why that section must remain verbatim.

**6. Summarize vs preserve.**

[VERIFY / INSERT the actual summarize-versus-preserve rule from implementation. Clue: inspect the context assembly code and per-section entries in `runs/20261218-105257/budget.json`; quote at least two section token counts and identify which were summarized and which preserved byte-exact.]

**7. Facts block.**

The control evaluation regressed on Q6. [VERIFY / INSERT exact Q6 output/score from both `eval.jsonl` and `eval_control.jsonl`; clue: match records by question ID and compare answer/score fields.] Explain what this shows about compression and factual retention.

### System 3 — Claude Code config

**8. Path-scoped rules.**

[VERIFY / INSERT exact YAML glob frontmatter from a real rule file. Clue: search `.claude/rules/` for `globs:` and quote the complete frontmatter. Explain why the glob covers files across directories better than a directory-level `CLAUDE.md`.]

**9. Forked skill.**

[VERIFY / INSERT exact `context: fork` and `allowed-tools:` lines. Clue: inspect the skill's `SKILL.md` frontmatter. Explain the isolation and least-privilege benefits, and what could happen without them.]

**10. Scope.**

[VERIFY / INSERT one exact project-level path and one exact user-level path from validator output. Clue: run `python -m ecommerce_team_config .` and capture the full output; name a concrete config file at each scope.]

### System 4 — Orchestration

**11. Push work down.**

The shift selected 17 of 40 defects, and the resulting hot state was 965 bytes. [VERIFY / INSERT SQL query name and exact database result count versus warm-tier total. Clue: inspect `shift_monitor/` for SQL and indexes; compare SQL result with warm tier count in the run output/SQLite database.] Explain why filtering occurs before model context construction.

**12. Crash recovery.**

[VERIFY / INSERT exact resume-versus-fresh condition and staleness threshold. Clue: inspect `shift_monitor/recovery.py` and its tests; quote the threshold and both branches. Explain when a fresh run with an injected summary is safer than resuming a checkpoint.]

**13. Small state.**

My `hot_state.json` measured 965 bytes. Explain why a persistent state budget matters for a process that runs every shift indefinitely. Evidence: `hot_state.json` and shift output. [If the file is not found, identify its actual run directory.]

---

## Part 2 — Synthesis

**14. Three layers.**

- **Model:** [Cite the actual prompt/instructions file; explain what reasoning it delegates to the model.]
- **Harness:** [Cite the actual loop/tool/validator enforcement code; explain what it deterministically controls.]
- **Orchestration:** [Cite the shift scheduler/state/recovery/query artifacts; explain what coordinates work across runs.]

**15. Deterministic vs prompt.**

[VERIFY / INSERT one enforced behavior with exact code/test citation (terminal tool, read-only allowlist, atomic write, or byte budget) and one prompt-guided behavior with prompt citation. Explain when each kind of control is appropriate.]

**16. Context, two faces.**

System 2 reduced 52,347 to 22,771 tokens (56.5%). System 4 retained a 965-byte `hot_state.json` while selecting 17 of 40 defects. Explain the shared information-selection principle and the difference between intra-session context assembly and cross-session persistence. Cite `budget.json`, evaluation files, and `hot_state.json`.

**17. Reliability you can't see in one run.**

[VERIFY / INSERT a specific test that exercises a failure/restart/repeated-action/invalid-input condition not demonstrated by a happy-path run. Clue: inspect test names in all four systems and cite the exact test and assertion.]

**18. Blast radius.**

[VERIFY / INSERT one system's realistic failure impact, the exact enforcement points and state it can affect, and a real kill switch (for example, disabling tool execution, stopping the process, revoking credentials, or routing to manual review). Do not describe a hypothetical control as implemented unless the code/config proves it.]

---

## Part 3 — Honest assessment

**19. What broke.**

[VERIFY / INSERT one real first-attempt failure and the fix. Clue: test output, error logs, Git history, or run traces. Cite both the failure and the corrected run/test.]

**20. What you'd change.**

[Write your own architectural change based on observed evidence. Cite at least two artifacts that motivated it; for example, System 2's Q6 regression and System 4's compact persistent state.]

---

## Evidence inventory

- **System 1 run summaries:** Build a Claims Intake Agent with a stop_reason-Driven Loop/exercises/03-dynamic-decomposition/solution/runs/20261218_105109/summary.md, Build a Claims Intake Agent with a stop_reason-Driven Loop/exercises/03-dynamic-decomposition/starter/runs/20261217_224845/summary.md, Build a Claims Intake Agent with a stop_reason-Driven Loop/exercises/03-dynamic-decomposition/starter/runs/20261217_225103/summary.md
- **System 1 traces:** Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/01-prune-tool-output/solution/data/transcript_48turns.json, Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/01-prune-tool-output/solution/data/lookup_order_response.json, Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/01-prune-tool-output/solution/data/eval_questions.json, Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/01-prune-tool-output/starter/data/transcript_48turns.json, Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/01-prune-tool-output/starter/data/lookup_order_response.json, Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/01-prune-tool-output/starter/data/eval_questions.json, Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/03-compress-with-budget/solution/data/transcript_48turns.json, Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/03-compress-with-budget/solution/data/lookup_order_response.json
- **System 2 budgets:** Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/04-assemble-and-locate/solution/runs/20261218-105257/budget.json, Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/04-assemble-and-locate/starter/runs/20261218-104819/budget.json, Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/04-assemble-and-locate/starter/runs/20261218-104417/budget.json
- **System 2 evaluations:** Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/04-assemble-and-locate/solution/runs/20261218-105257/eval.jsonl
- **System 2 control evaluations:** Engineer a Long-Conversation Context Strategy for a Retail Support Copilot/04-assemble-and-locate/solution/runs/20261218-105257/eval_control.jsonl
- **System 3 rule files:** Configure Claude Code for a Multi-Surface Monorepo Team/04-plan-mode-and-explore-decision-doc/solution/.claude/commands/review.md, Configure Claude Code for a Multi-Surface Monorepo Team/04-plan-mode-and-explore-decision-doc/solution/.claude/rules/react.md, Configure Claude Code for a Multi-Surface Monorepo Team/04-plan-mode-and-explore-decision-doc/solution/.claude/rules/tests.md, Configure Claude Code for a Multi-Surface Monorepo Team/04-plan-mode-and-explore-decision-doc/solution/.claude/rules/api.md, Configure Claude Code for a Multi-Surface Monorepo Team/04-plan-mode-and-explore-decision-doc/solution/.claude/standards/database.md, Configure Claude Code for a Multi-Surface Monorepo Team/04-plan-mode-and-explore-decision-doc/solution/.claude/standards/api.md, Configure Claude Code for a Multi-Surface Monorepo Team/04-plan-mode-and-explore-decision-doc/solution/.claude/standards/frontend.md, Configure Claude Code for a Multi-Surface Monorepo Team/04-plan-mode-and-explore-decision-doc/solution/.claude/standards/testing.md
- **System 3 skill files:** Configure Claude Code for a Multi-Surface Monorepo Team/04-plan-mode-and-explore-decision-doc/solution/.claude/skills/deploy-check/SKILL.md, Configure Claude Code for a Multi-Surface Monorepo Team/04-plan-mode-and-explore-decision-doc/starter/.claude/skills/deploy-check/SKILL.md, Configure Claude Code for a Multi-Surface Monorepo Team/03-author-forked-deploy-check-skill/solution/.claude/skills/deploy-check/SKILL.md, Configure Claude Code for a Multi-Surface Monorepo Team/03-author-forked-deploy-check-skill/starter/.claude/skills/deploy-check/SKILL.md
- **System 4 hot state:** Build a Multi-Shift Quality Monitoring System with Claude Orchestration/04-fork-scratchpad/solution/data/hot_state.json
- **System 4 recovery code:** Build a Multi-Shift Quality Monitoring System with Claude Orchestration/03-crash-recovery/solution/shift_monitor/recovery.py, Build a Multi-Shift Quality Monitoring System with Claude Orchestration/03-crash-recovery/starter/shift_monitor/recovery.py, Build a Multi-Shift Quality Monitoring System with Claude Orchestration/04-fork-scratchpad/solution/shift_monitor/recovery.py, Build a Multi-Shift Quality Monitoring System with Claude Orchestration/04-fork-scratchpad/starter/shift_monitor/recovery.py
- **System 4 scratchpad:** Build a Multi-Shift Quality Monitoring System with Claude Orchestration/04-fork-scratchpad/solution/data/shift_scratchpad.jsonl

## Completion checklist

- [ ] Replaced every `[VERIFY / INSERT ...]` marker with evidence and my own interpretation.
- [ ] Checked every path and run ID against files that exist.
- [ ] Compared `eval.jsonl` with `eval_control.jsonl` by question ID.
- [ ] Confirmed the exact stop-reason sequence and one claim's turn count/cost.
- [ ] Confirmed the exact glob, skill frontmatter, validator scope, SQL query, and recovery threshold.
- [ ] Copied the completed brief to `evidence/reflection-brief.md`.
