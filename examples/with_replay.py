"""Run a small suite using the recorder, then replay it 100x for free."""
import asyncio
from pathlib import Path

from agent_eval_suite import Case, Expectation, Runner
from agent_eval_suite.replay import Recorder


async def real_agent(q):
    # pretend this is a real LLM
    await asyncio.sleep(0.1)
    return f"answer to: {q}"


async def main():
    cases = [
        Case(f"q{i}", f"question {i}", Expectation(contains=[f"question {i}"]))
        for i in range(20)
    ]

    rec = Recorder("rec.json")
    async def recording(q):
        r = await real_agent(q)
        rec.record(q, r)
        return r

    print("recording…")
    await Runner(recording).run_all(cases, concurrency=4)
    rec.save()

    print("replaying 100x…")
    for _ in range(100):
        replayer = Recorder.load("rec.json")
        await Runner(replayer).run_all(cases, concurrency=8)
    Path("rec.json").unlink()


if __name__ == "__main__":
    asyncio.run(main())
