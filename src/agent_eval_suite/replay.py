"""Record agent I/O and replay deterministically in tests."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class Recorder:
    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)
        self._log: list[dict[str, Any]] = []

    def record(self, input: Any, output: Any) -> None:
        self._log.append({"input": input, "output": output})

    def save(self) -> None:
        self._path.write_text(json.dumps(self._log, indent=2))

    @classmethod
    def load(cls, path: str | Path) -> "Replayer":
        data = json.loads(Path(path).read_text())
        return Replayer(data)


class Replayer:
    def __init__(self, log: list[dict[str, Any]]) -> None:
        self._log = log
        self._idx = 0

    async def __call__(self, input: Any) -> Any:
        if self._idx >= len(self._log):
            raise IndexError(f"Replay exhausted at call {self._idx}")
        entry = self._log[self._idx]
        self._idx += 1
        return entry["output"]
