from __future__ import annotations

import json
from dataclasses import asdict
from typing import Any

from .runner import RunResult


class EvalReport:
    def __init__(self, results: list[RunResult]) -> None:
        self.results = results

    @property
    def total(self) -> int:
        return len(self.results)

    @property
    def passed(self) -> int:
        return sum(1 for r in self.results if r.passed)

    @property
    def failed(self) -> int:
        return self.total - self.passed

    @property
    def pass_rate(self) -> float:
        return self.passed / self.total if self.total else 0.0

    def by_tag(self, cases) -> dict[str, "EvalReport"]:
        tag_map: dict[str, list[RunResult]] = {}
        case_tags = {c.id: c.tags for c in cases}
        for r in self.results:
            for tag in case_tags.get(r.case_id, []):
                tag_map.setdefault(tag, []).append(r)
        return {tag: EvalReport(rs) for tag, rs in tag_map.items()}

    def to_json(self) -> str:
        return json.dumps({
            "total": self.total,
            "passed": self.passed,
            "failed": self.failed,
            "pass_rate": round(self.pass_rate, 4),
            "results": [
                {
                    "id": r.case_id,
                    "passed": r.passed,
                    "score": r.verdict.score,
                    "reason": r.verdict.reason,
                    "duration_s": round(r.duration_s, 3),
                    "error": r.error,
                }
                for r in self.results
            ],
        }, indent=2)

    def print_summary(self) -> None:
        try:
            from rich.table import Table
            from rich.console import Console
            from rich import box
            console = Console()
            t = Table(box=box.SIMPLE_HEAD)
            t.add_column("Case ID")
            t.add_column("Pass")
            t.add_column("Score", justify="right")
            t.add_column("Duration", justify="right")
            t.add_column("Reason")
            for r in self.results:
                t.add_row(
                    r.case_id,
                    "[green]✓[/green]" if r.passed else "[red]✗[/red]",
                    f"{r.verdict.score:.2f}",
                    f"{r.duration_s*1000:.0f}ms",
                    r.verdict.reason[:60],
                )
            console.print(t)
            console.print(
                f"[bold]{self.passed}/{self.total}[/bold] passed "
                f"({self.pass_rate*100:.1f}%)"
            )
        except ImportError:
            print(self.to_json())
