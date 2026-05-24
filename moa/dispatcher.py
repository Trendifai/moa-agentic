from __future__ import annotations
import asyncio
from enum import Enum
from typing import Any

from agentstate import State, BaseAgent, BaseCompressor


class DispatchMode(Enum):
    PARALLEL = "parallel"
    SEQUENTIAL = "sequential"
    ROUTED = "routed"


class Dispatcher:
    def __init__(
        self,
        agents: dict[str, BaseAgent],
        compressor: BaseCompressor,
        mode: DispatchMode = DispatchMode.PARALLEL,
    ):
        self.agents = agents
        self.compressor = compressor
        self.mode = mode

    async def dispatch(
        self,
        task: str,
        state: State,
        selected: list[str] | None = None,
    ) -> dict[str, State]:
        names = selected or list(self.agents.keys())

        if self.mode == DispatchMode.PARALLEL:
            return await self._dispatch_parallel(task, state, names)
        elif self.mode == DispatchMode.SEQUENTIAL:
            return await self._dispatch_sequential(task, state, names)
        else:
            return await self._dispatch_routed(task, state, names)

    async def _dispatch_parallel(
        self, task: str, state: State, names: list[str]
    ) -> dict[str, State]:
        async def run_one(name: str) -> tuple[str, State]:
            agent = self.agents[name]
            raw = await agent.run(task, state)
            compressed = await self.compressor.compress(name, raw, state)
            return name, compressed

        results = await asyncio.gather(*[run_one(n) for n in names])
        return dict(results)

    async def _dispatch_sequential(
        self, task: str, state: State, names: list[str]
    ) -> dict[str, State]:
        results: dict[str, State] = {}
        current = state
        for name in names:
            agent = self.agents[name]
            raw = await agent.run(task, current)
            current = await self.compressor.compress(name, raw, current)
            results[name] = current
        return results

    async def _dispatch_routed(
        self, task: str, state: State, names: list[str]
    ) -> dict[str, State]:
        return await self._dispatch_parallel(task, state, names)
