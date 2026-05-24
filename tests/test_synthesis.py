import json
import pytest
from agentstate import State
from moa.synthesis import SynthesisEngine


class TestSynthesisEngine:
    @pytest.fixture
    def engine(self):
        def mock_llm(prompt: str) -> str:
            if "Analyze these facts" in prompt:
                return "[]"
            if "Generate 3" in prompt:
                return json.dumps([
                    {"name": "A", "description": "Conservative", "confidence": 0.7},
                    {"name": "B", "description": "Balanced", "confidence": 0.85},
                    {"name": "C", "description": "Aggressive", "confidence": 0.6},
                ])
            if "select" in prompt.lower() or "best" in prompt.lower():
                return "Hypothesis B is recommended."
            return "None"
        return SynthesisEngine(llm_func=mock_llm)

    @pytest.mark.asyncio
    async def test_synthesize_produces_complete_state(self, engine):
        state = State(facts=["market growing 10%", "costs stable"])
        result = await engine.synthesize("test task", state)
        assert result.is_complete is True
        assert "synthesis completed" in result.decisions

    @pytest.mark.asyncio
    async def test_hypotheses_stored_in_meta(self, engine):
        state = State(facts=["fact"])
        result = await engine.synthesize("task", state)
        assert "hypotheses" in result.meta
        assert len(result.meta["hypotheses"]) == 3

    @pytest.mark.asyncio
    async def test_contradictions_empty(self, engine):
        state = State(facts=["fact"])
        result = await engine.synthesize("task", state)
        assert result.meta["contradictions"] == []

    @pytest.mark.asyncio
    async def test_final_answer_in_selected(self, engine):
        state = State(facts=["fact"])
        result = await engine.synthesize("task", state)
        selected = result.meta.get("selected", "")
        assert len(selected) > 0
