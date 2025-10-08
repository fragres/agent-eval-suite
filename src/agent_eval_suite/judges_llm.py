"""LLM-judge factory: pass an OpenAI-style chat client and you get a Judge."""
from __future__ import annotations

import json
from typing import Any

from .judge import Verdict


JUDGE_PROMPT = """You are a strict grader for an AI agent's response.

Expectation:
{expect}

Response:
{response}

Reply with a single JSON object:
{{"passed": true|false, "score": 0.0..1.0, "reason": "..."}}"""


def make_llm_judge(client, model: str, name: str = "llm"):
    """Returns a Judge object backed by an OpenAI-style chat completions client."""

    class _LlmJudge:
        def __init__(self, c, m, n):
            self._client = c
            self._model = m
            self.name = n

        def evaluate(self, response: Any, expect) -> Verdict:
            prompt = JUDGE_PROMPT.format(expect=expect, response=response)
            r = self._client.chat.completions.create(
                model=self._model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                response_format={"type": "json_object"},
            )
            try:
                content = r.choices[0].message.content
                d = json.loads(content)
                return Verdict(
                    passed=bool(d.get("passed", False)),
                    score=float(d.get("score", 0.0)),
                    reason=str(d.get("reason", "")),
                )
            except (json.JSONDecodeError, AttributeError, KeyError, IndexError) as e:
                return Verdict(False, 0.0, f"judge response parse error: {e}")

    return _LlmJudge(client, model, name)
