import pytest
from agentstate import State, BaseAgent, NoopCompressor
from moa.dispatcher import Dispatcher, DispatchMode


class EchoAgent(BaseAgent):
    def __init__(self, name: str):
        super().__init__(name)

    async def run(self, task: str, state: State) -> str:
        return f"{self.name} processed: {task}"


class TestDispatcher:
    @pytest.fixture
    def agents(self):
        return {
            "a": EchoAgent("A"),
            "b": EchoAgent("B"),
            "c": EchoAgent("C"),
        }

    @pytest.mark.asyncio
    async def test_parallel_dispatch(self, agents):
        d = Dispatcher(agents, NoopCompressor(), mode=DispatchMode.PARALLEL)
        results = await d.dispatch("task", State())
        assert len(results) == 3
        assert "a" in results
        assert "b" in results
        assert "c" in results

    @pytest.mark.asyncio
    async def test_sequential_dispatch(self, agents):
        d = Dispatcher(agents, NoopCompressor(), mode=DispatchMode.SEQUENTIAL)
        results = await d.dispatch("task", State())
        assert len(results) == 3

    @pytest.mark.asyncio
    async def test_parallel_all_get_same_initial_state(self, agents):
        initial = State(facts=["initial"])
        d = Dispatcher(agents, NoopCompressor(), mode=DispatchMode.PARALLEL)
        results = await d.dispatch("task", initial)
        for name, state in results.items():
            assert "initial" in state.facts, f"{name} missing initial fact"

    @pytest.mark.asyncio
    async def test_sequential_state_flows(self, agents):
        initial = State(facts=["start"])
        d = Dispatcher(agents, NoopCompressor(), mode=DispatchMode.SEQUENTIAL)
        results = await d.dispatch("task", initial)
        # In sequential mode, each agent adds to facts
        for name, state in results.items():
            assert len(state.facts) > 0

    @pytest.mark.asyncio
    async def test_selected_agents_only(self, agents):
        d = Dispatcher(agents, NoopCompressor(), mode=DispatchMode.PARALLEL)
        results = await d.dispatch("task", State(), selected=["a", "c"])
        assert "a" in results
        assert "b" not in results
        assert "c" in results
