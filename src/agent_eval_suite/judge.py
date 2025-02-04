"""Judges: decide whether an agent response satisfies an Expectation."""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable, Protocol


@dataclass
class Verdict:
    passed: bool
    score: float = 0.0
    reason: str = ""


class Judge(Protocol):
    name: str
    def evaluate(self, response: Any, expect) -> Verdict: ...


class ExactMatch:
    name = "exact"
    def evaluate(self, response, expect) -> Verdict:
        if expect.equals is None:
            return Verdict(True, 1.0, "no equals constraint")
        ok = str(response).strip() == expect.equals.strip()
        return Verdict(ok, 1.0 if ok else 0.0,
                       "exact match" if ok else f"got {response!r}")


class ContainsMatch:
    name = "contains"
    def evaluate(self, response, expect) -> Verdict:
        text = str(response)
        missing = [s for s in expect.contains if s not in text]
        forbidden = [s for s in expect.not_contains if s in text]
        if missing:
            return Verdict(False, 0.0, f"missing substrings: {missing}")
        if forbidden:
            return Verdict(False, 0.0, f"forbidden substrings present: {forbidden}")
        return Verdict(True, 1.0, "all substrings present")


class JsonPathMatch:
    name = "jsonpath"
    def evaluate(self, response, expect) -> Verdict:
        try:
            obj = json.loads(response) if isinstance(response, str) else response
        except (json.JSONDecodeError, TypeError):
            return Verdict(False, 0.0, "response is not valid JSON")
        for key, expected in expect.json_path.items():
            actual = _resolve(obj, key.split("."))
            if actual != expected:
                return Verdict(False, 0.0, f"{key}: expected {expected!r}, got {actual!r}")
        return Verdict(True, 1.0, "all json paths match")


def _resolve(obj: Any, parts: list[str]) -> Any:
    cur = obj
    for p in parts:
        if isinstance(cur, dict):
            cur = cur.get(p)
        elif isinstance(cur, list) and p.isdigit():
            i = int(p)
            cur = cur[i] if 0 <= i < len(cur) else None
        else:
            return None
    return cur


@dataclass
class LlmJudge:
    """Use an LLM to score the response. The caller supplies `judge_fn`."""
    name: str = "llm"
    judge_fn: Callable[[str, Any, str], Verdict] | None = None

    def evaluate(self, response, expect) -> Verdict:
        if self.judge_fn is None:
            raise RuntimeError("LlmJudge requires judge_fn")
        prompt = expect.judge_prompt or "Does the response satisfy the expectation?"
        return self.judge_fn(prompt, response, str(expect))
