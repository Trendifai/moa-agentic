import json
import pytest
from agentstate import State, BaseAgent, NoopCompressor
from moa import MoaOrchestrator, DispatchMode


class EchoAgent(BaseAgent):
    def __init__(self, name: str):
        super().__init__(name)

    async def run(self, task: str, state: State) -> str:
        return f"{self.name} processed: {task}"


class TestMoaOrchestrator:
    @pytest.mark.asyncio
    async def test_parallel_dispatch_all_agents(self):
        orchestrator = MoaOrchestrator(
            agents={
                "a": EchoAgent("A"),
                "b": EchoAgent("B"),
            },
            compressor=NoopCompressor(),
            dispatch_mode=DispatchMode.PARALLEL,
            max_rounds=1,
        )
        result = await orchestrator.run("test task")
        assert isinstance(result, State)
        assert len(result.facts) > 0

    @pytest.mark.asyncio
    async def test_selected_agents(self):
        orchestrator = MoaOrchestrator(
            agents={
                "a": EchoAgent("A"),
                "b": EchoAgent("B"),
                "c": EchoAgent("C"),
            },
            compressor=NoopCompressor(),
            dispatch_mode=DispatchMode.PARALLEL,
            max_rounds=1,
        )
        result = await orchestrator.run("task", selected_agents=["a", "c"])
        assert isinstance(result, State)

    @pytest.mark.asyncio
    async def test_with_synthesis(self):
        def mock_llm(prompt: str) -> str:
            if "Generate 3" in prompt:
                return json.dumps([
                    {"name": "H1", "description": "d1", "confidence": 0.5},
                ])
            if "Analyze these facts" in prompt:
                return "[]"
            return "Final answer."
        orchestrator = MoaOrchestrator(
            agents={"a": EchoAgent("A")},
            compressor=NoopCompressor(),
            synthesis_llm=mock_llm,
            max_rounds=1,
        )
        result = await orchestrator.run("task")
        assert result.is_complete is True
        assert "hypotheses" in result.meta

    @pytest.mark.asyncio
    async def test_initial_state_preserved(self):
        initial = State(facts=["seed"])
        orchestrator = MoaOrchestrator(
            agents={"a": EchoAgent("A")},
            compressor=NoopCompressor(),
            max_rounds=1,
        )
        result = await orchestrator.run("task", initial_state=initial)
        assert "seed" in result.facts

    @pytest.mark.asyncio
    async def test_complete_flag_stops_early(self):
        state = State(facts=[], is_complete=True)
        orchestrator = MoaOrchestrator(
            agents={"a": EchoAgent("A")},
            compressor=NoopCompressor(),
            max_rounds=5,
        )
        result = await orchestrator.run("task", initial_state=state)
        assert result.is_complete is True
