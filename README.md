# moa-agentic

**Mixture of Agents — Pattern Orchestrator**

![Diagram](docs/diagram.svg)

`moa-agentic` implements the **Mixture of Agents (MOA)** pattern: dispatch a task to multiple specialist agents in parallel, collect their structured state, cross-reference for contradictions, generate competing hypotheses, and synthesize the best answer.

Built on [`agentstate`](https://github.com/Trendifai/agentstate) — the structured state handoff protocol.

## Why MOA?

Multiple agents looking at the same problem from different angles produce better results than a single agent:

- **KIMIYA** analyzes financials and chemistry
- **VANGUARD** evaluates market and logistics
- **CLARTÉ** checks quality and visuals

The orchestrator cross-references their outputs, detects contradictions, generates 3 competing hypotheses (conservative / balanced / aggressive), and selects the best one.

## Quick Start

```bash
pip install moa-agentic
```

```python
import asyncio
from agentstate import State, BaseAgent, LLMCompressor
from moa import MoaOrchestrator, DispatchMode

class MyAnalyst(BaseAgent):
    def __init__(self):
        super().__init__("MyAnalyst")
    async def run(self, task: str, state: State) -> str:
        return f"Analysis for: {task}"

async def main():
    orchestrator = MoaOrchestrator(
        agents={"analyst": MyAnalyst()},
        compressor=LLMCompressor(llm_func=some_llm),
        synthesis_llm=some_llm,
        dispatch_mode=DispatchMode.PARALLEL,
    )
    result = await orchestrator.run("Evaluate product launch")
    print(result.to_dict())

asyncio.run(main())
```

## Installation

```bash
pip install moa-agentic                  # core (requires agentstate)
pip install "moa-agentic[llm]"           # with httpx for API calls
pip install "moa-agentic[dev]"           # with test dependencies
```

From source:

```bash
git clone https://github.com/Trendifai/moa-agentic.git
cd moa-agentic
pip install -e ".[dev]"
```

## Architecture

```
                    ┌──────────────────────┐
                    │  POLARIS (Orchestrator) │
                    │  dispatch / fact-check  │
                    └──────────┬───────────┘
                               │ dispatch task + state
            ┌──────────────────┼──────────────────┐
            ▼                  ▼                  ▼
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │   KIMIYA     │  │  VANGUARD    │  │   CLARTÉ     │
    │  Financial   │  │   Market     │  │   Quality    │
    └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
           │                 │                 │
           └─────────────────┼─────────────────┘
                             │ compressed state
                    ┌────────▼────────┐
                    │  Synthesis       │
                    │  fact-check      │
                    │  3 hypotheses    │
                    │  select best     │
                    └────────┬────────┘
                             │ final answer
```

## Components

| Component | Description |
|-----------|-------------|
| **`MoaOrchestrator`** | Top-level orchestrator: dispatch → collect → synthesize |
| **`Dispatcher`** | Routes tasks to agents in `PARALLEL`, `SEQUENTIAL`, or `ROUTED` mode |
| **`SynthesisEngine`** | Cross-references outputs, detects contradictions, generates 3 hypotheses, selects best |
| **`MoaState`** | Extended state with `hypotheses`, `contradictions`, `selected_hypothesis` helpers |

## Dispatch Modes

| Mode | Behavior | Best for |
|------|----------|----------|
| `PARALLEL` | All agents run simultaneously with same initial state | Independent analyses (market + finance + tech) |
| `SEQUENTIAL` | Agents run in order, state flows through each | Pipelines where order matters |
| `ROUTED` | Dispatch to a subset of agents by name | Conditional routing based on task |

## Examples

```bash
# 1. Basic MOA with mock agents (no API key needed)
python examples/01_quickstart.py

# 2. With real DeepSeek / Gemini LLM
export DEEPSEEK_API_KEY="sk-..."
python examples/02_with_llm.py

# 3. Custom domain (medical consultation scenario)
python examples/03_custom_domain.py
```

## Use Cases

- **Product launch analysis** — evaluate market, finance, and technical feasibility in parallel
- **Risk assessment** — multiple agents analyze different risk dimensions, synthesis reconciles
- **Research synthesis** — parallel literature review, cross-reference findings
- **Multi-domain decision support** — any scenario requiring diverse expert perspectives

## Run Tests

```bash
pip install -e ".[dev]"
pytest
```

## Related

- [`agentstate`](https://github.com/Trendifai/agentstate) — Structured State Handoff Protocol (this project uses it)
- [Mixture of Agents paper](https://arxiv.org/abs/2406.04692) — Together AI, 2024

## License

MIT
