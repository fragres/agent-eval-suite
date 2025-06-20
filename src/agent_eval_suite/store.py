"""SQLite-backed result store for tracking regressions over time."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from .runner import RunResult


class ResultStore:
    def __init__(self, db_path: str | Path = "eval_results.sqlite") -> None:
        self._db = Path(db_path)
        self._conn = sqlite3.connect(str(self._db))
        self._init()

    def _init(self) -> None:
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                ts TEXT NOT NULL,
                case_id TEXT NOT NULL,
                passed INTEGER NOT NULL,
                score REAL,
                duration_s REAL,
                reason TEXT,
                error TEXT
            )
        """)
        self._conn.commit()

    def save(self, run_id: str, results: list[RunResult]) -> None:
        ts = datetime.utcnow().isoformat()
        rows = [
            (run_id, ts, r.case_id, int(r.passed), r.verdict.score,
             r.duration_s, r.verdict.reason, r.error)
            for r in results
        ]
        self._conn.executemany(
            "INSERT INTO runs (run_id, ts, case_id, passed, score, duration_s, reason, error) "
            "VALUES (?,?,?,?,?,?,?,?)",
            rows,
        )
        self._conn.commit()

    def regressions(self, run_id: str, baseline_run_id: str) -> list[str]:
        """Return case IDs that passed in baseline but failed in run_id."""
        cur = self._conn.execute(
            "SELECT case_id FROM runs WHERE run_id=? AND passed=1", (baseline_run_id,)
        )
        baseline_passed = {row[0] for row in cur}
        cur = self._conn.execute(
            "SELECT case_id FROM runs WHERE run_id=? AND passed=0", (run_id,)
        )
        now_failed = {row[0] for row in cur}
        return sorted(baseline_passed & now_failed)

    def close(self) -> None:
        self._conn.close()
