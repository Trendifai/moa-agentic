from __future__ import annotations
from typing import Callable

from agentstate import State, BaseAgent, BaseCompressor, TokenTracker, PipelineHooks

from .dispatcher import Dispatcher, DispatchMode
from .synthesis import SynthesisEngine


class MoaOrchestrator:
    def __init__(
        self,
        agents: dict[str, BaseAgent],
        compressor: BaseCompressor,
        synthesis_llm: Callable[[str], str] | None = None,
        dispatch_mode: DispatchMode = DispatchMode.PARALLEL,
        max_rounds: int = 2,
        tracker: TokenTracker | None = None,
        hooks: PipelineHooks | None = None,
    ):
        self.agents = agents
        self.compressor = compressor
        self.dispatcher = Dispatcher(agents, compressor, mode=dispatch_mode)
        self.synthesis_engine = SynthesisEngine(llm_func=synthesis_llm) if synthesis_llm else None
        self.max_rounds = max_rounds
        self.tracker = tracker or TokenTracker()
        self.hooks = hooks or PipelineHooks()

    async def run(
        self,
        task: str,
        initial_state: State | None = None,
        selected_agents: list[str] | None = None,
    ) -> State:
        state = initial_state or State()

        if self.hooks.on_pipeline_start:
            await self._call_hook(self.hooks.on_pipeline_start, task, state)

        for round_idx in range(self.max_rounds):
            if state.is_complete:
                break

            if self.hooks.on_iteration_start:
                await self._call_hook(self.hooks.on_iteration_start, round_idx)

            results = await self.dispatcher.dispatch(task, state, selected_agents)

            merged = await self._merge_results(task, state, results)
            state = merged

            if self.synthesis_engine and self._all_agents_reported(results, selected_agents):
                state = await self.synthesis_engine.synthesize(task, state)

            if self.hooks.on_compress:
                await self._call_hook(self.hooks.on_compress, "moa_merge", merged)

        if self.hooks.on_pipeline_complete:
            await self._call_hook(self.hooks.on_pipeline_complete, state, self.tracker)

        return state

    async def _merge_results(
        self,
        task: str,
        base: State,
        results: dict[str, State],
    ) -> State:
        all_facts = list(base.facts)
        all_decisions = list(base.decisions)
        all_pending = list(base.pending)
        meta = dict(base.meta)

        for name, agent_state in results.items():
            for f in agent_state.facts:
                if f not in all_facts:
                    all_facts.append(f)
            for d in agent_state.decisions:
                if d not in all_decisions:
                    all_decisions.append(d)
            for p in agent_state.pending:
                if p not in all_pending:
                    all_pending.append(p)
            meta[f"{name}_state"] = agent_state.to_dict()

        return State(
            facts=all_facts,
            decisions=all_decisions,
            pending=all_pending,
            is_complete=any(s.is_complete for s in results.values()),
            meta=meta,
        )

    def _all_agents_reported(
        self,
        results: dict[str, State],
        selected: list[str] | None,
    ) -> bool:
        names = selected or list(self.agents.keys())
        return all(name in results for name in names)

    async def _call_hook(self, hook, *args, **kwargs):
        result = hook(*args, **kwargs)
        import inspect
        if inspect.iscoroutine(result):
            return await result
        return result
