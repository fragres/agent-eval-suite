"""Load test cases from YAML files."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .case import Case, Expectation


def load_yaml(path: str | Path) -> list[Case]:
    data = yaml.safe_load(Path(path).read_text())
    if isinstance(data, dict) and "cases" in data:
        data = data["cases"]
    return [_parse(d) for d in data]


def _parse(d: dict[str, Any]) -> Case:
    exp_raw = d.get("expect", {})
    expect = Expectation(
        contains=exp_raw.get("contains", []),
        not_contains=exp_raw.get("not_contains", []),
        equals=exp_raw.get("equals"),
        json_path=exp_raw.get("json_path", {}),
        judge=exp_raw.get("judge"),
        judge_prompt=exp_raw.get("judge_prompt"),
    )
    return Case(
        id=d["id"],
        input=d["input"],
        expect=expect,
        tags=d.get("tags", []),
        metadata=d.get("metadata", {}),
        timeout_s=d.get("timeout_s", 60.0),
    )
