from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable

from .case import Case
from .judge import ContainsMatch, ExactMatch, JsonPathMatch, Judge, Verdict


AgentFn = Callable[[Any], Awaitable[Any]]


@dataclass
class RunResult:
    case_id: str
    passed: bool
    verdict: Verdict
    response: Any = None
    error: str | None = None
    duration_s: float = 0.0


class Runner:
    def __init__(self, agent_fn: AgentFn, judges: list[Judge] | None = None) -> None:
        self.agent_fn = agent_fn
        self._judges: dict[str, Judge] = {}
        for j in (judges or [ExactMatch(), ContainsMatch(), JsonPathMatch()]):
            self._judges[j.name] = j

    def register_judge(self, judge: Judge) -> None:
        self._judges[judge.name] = judge

    async def run_one(self, case: Case) -> RunResult:
        t0 = time.perf_counter()
        try:
            coro = self.agent_fn(case.input)
            try:
                response = await asyncio.wait_for(coro, timeout=case.timeout_s)
            except asyncio.TimeoutError:
                raise TimeoutError(f"case {case.id} exceeded {case.timeout_s}s")
        except Exception as e:
            return RunResult(
                case_id=case.id, passed=False,
                verdict=Verdict(False, 0.0, f"{type(e).__name__}: {e}"),
                error=str(e), duration_s=time.perf_counter() - t0,
            )

        judge_name = case.expect.judge or self._pick_judge(case)
        judge = self._judges.get(judge_name, ContainsMatch())
        verdict = judge.evaluate(response, case.expect)
        return RunResult(
            case_id=case.id, passed=verdict.passed, verdict=verdict,
            response=response, duration_s=time.perf_counter() - t0,
        )

    async def run_all(self, cases: list[Case], concurrency: int = 4) -> list[RunResult]:
        sem = asyncio.Semaphore(concurrency)
        async def bounded(c):
            async with sem:
                return await self.run_one(c)
        return await asyncio.gather(*(bounded(c) for c in cases))

    def _pick_judge(self, case: Case) -> str:
        if case.expect.equals:
            return "exact"
        if case.expect.json_path:
            return "jsonpath"
        return "contains"
