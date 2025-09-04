import tempfile
from pathlib import Path

from agent_eval_suite.runner import RunResult
from agent_eval_suite.judge import Verdict
from agent_eval_suite.store import ResultStore


def make(case_id, passed):
    return RunResult(case_id=case_id, passed=passed,
                     verdict=Verdict(passed, 1.0 if passed else 0.0, "ok"),
                     duration_s=0.1)


def test_store_records_and_finds_regressions():
    with tempfile.TemporaryDirectory() as d:
        s = ResultStore(Path(d) / "h.sqlite")
        s.save("baseline", [make("a", True), make("b", True), make("c", False)])
        s.save("current", [make("a", True), make("b", False), make("c", False)])
        regs = s.regressions("current", "baseline")
        assert regs == ["b"]
        s.close()
