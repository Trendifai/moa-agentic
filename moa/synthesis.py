from __future__ import annotations
import json
from typing import Callable

from agentstate import State


class SynthesisEngine:
    def __init__(self, llm_func: Callable[[str], str]):
        self.llm_func = llm_func

    async def synthesize(self, task: str, state: State) -> State:
        contradictions = await self._find_contradictions(task, state)
        hypotheses = await self._generate_hypotheses(task, state, contradictions)
        final = await self._select_best(task, state, hypotheses)

        meta = dict(state.meta)
        meta["contradictions"] = contradictions
        meta["hypotheses"] = hypotheses
        meta["selected"] = final

        return State(
            facts=list(state.facts) + [final] if final else list(state.facts),
            decisions=list(state.decisions) + ["synthesis completed"],
            pending=[],
            is_complete=True,
            meta=meta,
        )

    async def _find_contradictions(self, task: str, state: State) -> list[str]:
        prompt = f"""Analyze these facts for contradictions or inconsistencies:

FACTS:
{json.dumps(state.facts, indent=2)}

DECISIONS:
{json.dumps(state.decisions, indent=2)}

List any contradictions found. Return ONLY valid JSON array of strings.
If none found, return []"""

        response = self.llm_func(prompt)
        cleaned = response.strip().removeprefix("```json").removeprefix("```JSON").removesuffix("```").strip()
        try:
            return json.loads(cleaned) if isinstance(json.loads(cleaned), list) else []
        except json.JSONDecodeError:
            return []

    async def _generate_hypotheses(self, task: str, state: State, contradictions: list[str]) -> list[dict]:
        prompt = f"""Based on the following data, generate 3 competing hypotheses.

TASK: {task}

FACTS:
{json.dumps(state.facts, indent=2)}

CONFLICTING SIGNALS:
{json.dumps(contradictions, indent=2)}

Generate 3 hypotheses:
1. Pessimistic/conservative scenario
2. Balanced/most likely scenario
3. Optimistic/best case scenario

Return ONLY valid JSON array:
[{{"name": "Hypothesis A - Pessimistic", "description": "...", "confidence": 0-1}},
 {{"name": "Hypothesis B - Balanced", "description": "...", "confidence": 0-1}},
 {{"name": "Hypothesis C - Optimistic", "description": "...", "confidence": 0-1}}]"""

        response = self.llm_func(prompt)
        cleaned = response.strip().removeprefix("```json").removeprefix("```JSON").removesuffix("```").strip()
        try:
            hyps = json.loads(cleaned)
            return hyps if isinstance(hyps, list) else []
        except json.JSONDecodeError:
            return []

    async def _select_best(self, task: str, state: State, hypotheses: list[dict]) -> str:
        if not hypotheses:
            return "No synthesis generated."

        prompt = f"""Select the best hypothesis for the task.

TASK: {task}

HYPOTHESES:
{json.dumps(hypotheses, indent=2)}

Return ONLY a short final answer that synthesizes the best hypothesis into
a clear recommendation. Use facts from the hypothesis. Max 3 sentences."""

        return self.llm_func(prompt).strip()
