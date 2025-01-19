from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Expectation:
    """What a Case expects to be true about the agent's response."""
    contains: list[str] = field(default_factory=list)
    not_contains: list[str] = field(default_factory=list)
    equals: str | None = None
    json_path: dict[str, Any] = field(default_factory=dict)
    judge: str | None = None              # name of a registered judge
    judge_prompt: str | None = None       # custom prompt for an LLM judge


@dataclass
class Case:
    """A single test case for an agent."""
    id: str
    input: str | dict[str, Any]
    expect: Expectation = field(default_factory=Expectation)
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    timeout_s: float = 60.0

    def __post_init__(self) -> None:
        if not self.id:
            raise ValueError("Case.id required")
