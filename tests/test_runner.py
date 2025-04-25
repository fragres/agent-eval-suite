import asyncio
import pytest

from agent_eval_suite import Case, Expectation, Runner
from agent_eval_suite.runner import RunResult


async def echo_agent(inp):
    return str(inp)


async def json_agent(inp):
    return '{"name": "Alice", "age": 30}'


async def slow_agent(inp):
    await asyncio.sleep(10)
    return "done"


def run(coro):
    return asyncio.run(coro)


def test_contains_pass():
    case = Case("t1", "hello world", Expectation(contains=["hello"]))
    r = run(Runner(echo_agent).run_one(case))
    assert r.passed


def test_contains_fail():
    case = Case("t2", "hi", Expectation(contains=["goodbye"]))
    r = run(Runner(echo_agent).run_one(case))
    assert not r.passed


def test_exact_match():
    case = Case("t3", "abc", Expectation(equals="abc"))
    r = run(Runner(echo_agent).run_one(case))
    assert r.passed


def test_json_path():
    case = Case("t4", "x", Expectation(json_path={"name": "Alice", "age": 30}))
    r = run(Runner(json_agent).run_one(case))
    assert r.passed


def test_timeout_fails_gracefully():
    case = Case("t5", "x", timeout_s=0.05)
    r = run(Runner(slow_agent).run_one(case))
    assert not r.passed
    assert r.error is not None
