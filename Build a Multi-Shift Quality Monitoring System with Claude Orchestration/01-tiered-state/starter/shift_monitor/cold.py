"""Cold tier: monthly Markdown summaries derived deterministically from the warm tier."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .warm import WarmStore


@dataclass
class ColdStore:
    store: WarmStore
    cold_dir: Path

    def write_monthly_summary(self, year: int, month: int) -> Path:
        month_label = f"{year:04d}-{month:02d}"
        target = self.cold_dir / f"{month_label}.md"

        total = self.store.count_for_month(year, month)
        top_components = self.store.top_components_for_month(year, month, n=3)

        lines = [
            f"# {month_label}",
            "",
            f"Total defects: {total}",
            "",
            "## Top components",
        ]

        if top_components:
            lines.extend(
                f"- {component}: {count} defects"
                for component, count in top_components
            )
        else:
            lines.append("- No defects recorded.")

        self.cold_dir.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return target
