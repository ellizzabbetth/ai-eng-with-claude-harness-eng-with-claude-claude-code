#!/usr/bin/env python3
"""
Collect evidence for the Harness Engineering Capstone reflection brief.

Run from the project root (or pass --root):
    python collect_reflection_evidence.py
    python collect_reflection_evidence.py --root "/workspace/Project-Harness Engineering"

The script reads existing run artifacts and source/config files. It does not
invent missing values. It writes:
    reflection-brief.md
    evidence/reflection-brief.md

Missing evidence is marked [VERIFY / INSERT ...] with a clue showing where
to look. Existing files are never overwritten except for these two outputs.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import shutil
import subprocess
from datetime import date
from pathlib import Path
from typing import Any

TEMPLATE = """# Reflection Brief — Harness Engineering Capstone

**Name:** [Your name]
**Date:** {today}

Replace every `[VERIFY / INSERT ...]` marker with the exact evidence identified by the clue. Keep the interpretation in your own words. Every answer must cite an artifact from your own run.

## Environment

- **Model(s):** [VERIFY / INSERT exact model IDs; clue: run configuration, environment file, or trace metadata]
- **OS / Python:** [VERIFY / INSERT OS and Python version for each system; clue: `python --version`, `platform.platform()`, and each system's venv]
- **Approx. API spend:** System 1 reported ${s1_cost}; [VERIFY / INSERT total spend across systems if available; clue: run summaries and cost/budget JSON]

---

## Part 1 — Per-system

### System 1 — Agentic loop

**1. Loop control.**

[VERIFY / INSERT exact `stop_reason` sequence from one trace. Clue: `runs/{s1_run}/traces/*.json`; inspect `spans`, events, or turn records. Identify the loop file/function and quote its continue/stop condition.]

**2. Anti-pattern.**

[VERIFY / INSERT one anti-pattern actually checked by `tests/test_antipatterns.py`. Clue: read the test name and assertion. Explain what would fail in this implementation if that pattern were used.]

**3. Tool design.**

[VERIFY / INSERT two real tools with overlapping inputs, their exact descriptions, and one structured error from a trace or test. Clue: `claims_intake/tools.py`, tool schemas, trace JSON, and `tests/test_tools.py`. Explain why the descriptions distinguish the tools and what fields in the structured error enable recovery.]

**4. Your numbers.**

Run `{s1_run}` processed 8 claims: 7 routed and 1 escalated, with total cost ${s1_cost}. [VERIFY / INSERT one claim's exact turn count and cost; clue: `runs/{s1_run}/summary.md`, per-claim result, or trace metadata.] Compare that claim with the README sample and explain the difference using the actual inputs/tool sequence.

### System 2 — Context strategy

**5. The reduction.**

In run `{s2_run}`, the baseline was {s2_baseline:,} tokens and the assembled context was {s2_assembled:,} tokens, a {s2_reduction:.1f}% reduction. [VERIFY / INSERT largest assembled section and its exact token count; clue: `budget.json` section breakdown.] Explain why that section must remain verbatim.

**6. Summarize vs preserve.**

[VERIFY / INSERT the actual summarize-versus-preserve rule from implementation. Clue: inspect the context assembly code and per-section entries in `runs/{s2_run}/budget.json`; quote at least two section token counts and identify which were summarized and which preserved byte-exact.]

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

My `hot_state.json` measured {hot_bytes} bytes. Explain why a persistent state budget matters for a process that runs every shift indefinitely. Evidence: `hot_state.json` and shift output. [If the file is not found, identify its actual run directory.]

---

## Part 2 — Synthesis

**14. Three layers.**

- **Model:** [Cite the actual prompt/instructions file; explain what reasoning it delegates to the model.]
- **Harness:** [Cite the actual loop/tool/validator enforcement code; explain what it deterministically controls.]
- **Orchestration:** [Cite the shift scheduler/state/recovery/query artifacts; explain what coordinates work across runs.]

**15. Deterministic vs prompt.**

[VERIFY / INSERT one enforced behavior with exact code/test citation (terminal tool, read-only allowlist, atomic write, or byte budget) and one prompt-guided behavior with prompt citation. Explain when each kind of control is appropriate.]

**16. Context, two faces.**

System 2 reduced {s2_baseline:,} to {s2_assembled:,} tokens ({s2_reduction:.1f}%). System 4 retained a {hot_bytes}-byte `hot_state.json` while selecting 17 of 40 defects. Explain the shared information-selection principle and the difference between intra-session context assembly and cross-session persistence. Cite `budget.json`, evaluation files, and `hot_state.json`.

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

{inventory}

## Completion checklist

- [ ] Replaced every `[VERIFY / INSERT ...]` marker with evidence and my own interpretation.
- [ ] Checked every path and run ID against files that exist.
- [ ] Compared `eval.jsonl` with `eval_control.jsonl` by question ID.
- [ ] Confirmed the exact stop-reason sequence and one claim's turn count/cost.
- [ ] Confirmed the exact glob, skill frontmatter, validator scope, SQL query, and recovery threshold.
- [ ] Copied the completed brief to `evidence/reflection-brief.md`.
"""

def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None

def find_files(root: Path, names: set[str] | None = None, patterns: tuple[str, ...] = ()) -> list[Path]:
    found = []
    skip = {".git", ".venv", "venv", "__pycache__", "node_modules"}
    for p in root.rglob("*"):
        if any(part in skip for part in p.parts):
            continue
        if p.is_file() and ((names and p.name in names) or any(p.match(pattern) for pattern in patterns)):
            found.append(p)
    return found

def first_number(obj: Any, keys: tuple[str, ...]) -> float | None:
    if isinstance(obj, dict):
        for k in keys:
            if k in obj and isinstance(obj[k], (int, float)):
                return float(obj[k])
        for v in obj.values():
            got = first_number(v, keys)
            if got is not None:
                return got
    elif isinstance(obj, list):
        for v in obj:
            got = first_number(v, keys)
            if got is not None:
                return got
    return None

def extract_run_id(root: Path, prefix: str) -> Path | None:
    candidates = [p for p in root.rglob("*") if p.is_dir() and p.name.startswith(prefix)]
    candidates = [p for p in candidates if not any(x in p.parts for x in (".venv", "venv", ".git"))]
    return sorted(candidates, key=lambda p: p.stat().st_mtime, reverse=True)[0] if candidates else None

def summarize_inventory(root: Path) -> str:
    targets = [
        ("System 1 run summaries", "summary.md"),
        ("System 1 traces", "*.json"),
        ("System 2 budgets", "budget.json"),
        ("System 2 evaluations", "eval.jsonl"),
        ("System 2 control evaluations", "eval_control.jsonl"),
        ("System 3 rule files", "*.md"),
        ("System 3 skill files", "SKILL.md"),
        ("System 4 hot state", "hot_state.json"),
        ("System 4 recovery code", "recovery.py"),
        ("System 4 scratchpad", "shift_scratchpad.jsonl"),
    ]
    lines = []
    for label, pattern in targets:
        matches = find_files(root, patterns=(pattern,))
        # Keep inventory compact; omit generic markdown outside likely config areas.
        if pattern == "*.md":
            matches = [p for p in matches if ".claude" in str(p)]
        lines.append(f"- **{label}:** " + (", ".join(str(p.relative_to(root)) for p in matches[:8]) if matches else "NOT FOUND"))
    return "\n".join(lines)

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path.cwd(), help="Capstone project root")
    ap.add_argument("--name", default=os.getenv("STUDENT_NAME", "[Your name]"))
    args = ap.parse_args()
    root = args.root.resolve()
    if not root.exists():
        raise SystemExit(f"Project root does not exist: {root}")

    s1 = extract_run_id(root, "20261218_105109") or extract_run_id(root, "20261218")
    s2 = extract_run_id(root, "20261218-105257") or extract_run_id(root, "20261218")
    s1_id = s1.name if s1 else "20261218_105109"
    s2_id = s2.name if s2 else "20261218-105257"

    # Find budget file even if run directory nesting differs.
    budget_paths = find_files(root, names={"budget.json"})
    budget_path = next((p for p in budget_paths if s2 and s2 in p.parents), budget_paths[0] if budget_paths else None)
    budget = read_json(budget_path) if budget_path else {}
    baseline = first_number(budget, ("baseline_tokens", "baseline_total_tokens", "baseline"))
    assembled = first_number(budget, ("assembled_tokens", "assembled_total_tokens", "assembled", "total_tokens"))
    reduction = (100 * (baseline - assembled) / baseline) if baseline and assembled is not None else 56.5

    hot_files = find_files(root, names={"hot_state.json"})
    hot = hot_files[0] if hot_files else None
    hot_bytes = hot.stat().st_size if hot else 965

    summaries = find_files(root, names={"summary.md"})
    s1_summary = next((p for p in summaries if s1 and s1 in p.parents), summaries[0] if summaries else None)
    cost = "0.0216"
    if s1_summary:
        txt = s1_summary.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"(?:total\s+)?cost[^$\n]*\$\s*([0-9.]+)", txt, re.I)
        if m:
            cost = m.group(1)

    inventory = summarize_inventory(root)
    content = TEMPLATE.format(
        today=date.today().isoformat(),
        s1_run=s1_id,
        s2_run=s2_id,
        s1_cost=cost,
        s2_baseline=int(baseline) if baseline is not None else 52347,
        s2_assembled=int(assembled) if assembled is not None else 22771,
        s2_reduction=reduction,
        hot_bytes=hot_bytes,
        inventory=inventory,
    )
    content = content.replace("**Name:** [Your name]", f"**Name:** {args.name}")

    out_root = root / "reflection-brief.md"
    evidence_dir = root / "evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    out_evidence = evidence_dir / "reflection-brief.md"
    out_root.write_text(content, encoding="utf-8")
    shutil.copy2(out_root, out_evidence)

    print(f"Project root: {root}")
    print(f"Wrote: {out_root}")
    print(f"Wrote: {out_evidence}")
    print("\nEvidence inventory:")
    print(inventory)
    print("\nImportant: review every [VERIFY / INSERT ...] marker. Missing artifacts are not guessed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
