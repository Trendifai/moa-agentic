# moa-agentic

**Generic Mixture of Agents (MOA) Orchestrator**

![Diagram](docs/diagram.svg)

`moa-agentic` provides the **orchestration pattern** for Mixture of Agents: dispatch a task to multiple specialist agents in parallel, collect structured state, cross-reference for contradictions, generate competing hypotheses, and synthesize the best answer.

**You bring the agents. The framework brings the pattern.**

Built on [`agentstate`](https://github.com/Trendifai/agentstate) — the structured state handoff protocol.

## Why MOA?

Multiple agents analyzing the same problem from different perspectives produce richer, more reliable results than a single agent. The orchestrator:

1. **Dispatches** your task to N specialist agents simultaneously
2. **Collects** their structured state (compressed via agentstate)
3. **Cross-references** for contradictions between specialists
4. **Generates** competing hypotheses (pessimistic / balanced / optimistic)
5. **Synthesizes** the best answer

You define the agents. The pattern is generic.

## Quick Start

```bash
pip install moa-agentic
```

```python
import asyncio
from agentstate import State, BaseAgent, LLMCompressor
from moa import MoaOrchestrator, DispatchMode

class FinancialAnalyst(BaseAgent):
    def __init__(self):
        super().__init__("Finance")
    async def run(self, task: str, state: State) -> str:
        return f"Financial analysis: ROI projection for {task}..."

class MarketAnalyst(BaseAgent):
    def __init__(self):
        super().__init__("Market")
    async def run(self, task: str, state: State) -> str:
        return f"Market analysis: competitive landscape for {task}..."

async def main():
    orchestrator = MoaOrchestrator(
        agents={
            "finance": FinancialAnalyst(),
            "market": MarketAnalyst(),
        },
        compressor=LLMCompressor(llm_func=some_llm),
        synthesis_llm=some_llm,
        dispatch_mode=DispatchMode.PARALLEL,
    )
    result = await orchestrator.run("Evaluate product launch feasibility")
    print(result.to_dict())

asyncio.run(main())
```

## Installation

```bash
pip install moa-agentic                  # core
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
                    ┌──────────────────────────┐
                    │   Orchestrator            │
                    │   dispatch / fact-check   │
                    │   synthesize              │
                    └──────────┬───────────────┘
                               │ task + initial state
            ┌──────────────────┼──────────────────┐
            ▼                  ▼                  ▼
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │ Specialist A │  │ Specialist B │  │ Specialist C │
    │ (your agent) │  │ (your agent) │  │ (your agent) │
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

## Customization Guide

Every component is pluggable. Here is how to adapt `moa-agentic` to your domain.

### 1. Custom Agents

Write agents that extend `agentstate.BaseAgent`. Each agent receives the `task` string and the current `State`. Return raw text (the compressor will handle compression).

```python
from agentstate import State, BaseAgent

class LegalAnalyst(BaseAgent):
    def __init__(self):
        super().__init__("LegalReview")

    async def run(self, task: str, state: State) -> str:
        # Call your LLM, API, or internal logic here
        return "Regulatory compliance check passed. Key risks identified: GDPR article 17..."
```

You can create agents for any domain: legal, medical, technical, financial, creative, etc.

### 2. Custom Dispatch Mode

Choose how agents are called:

| Mode | Behavior | Best for |
|------|----------|----------|
| `PARALLEL` | All agents run simultaneously with same state | Independent analyses (default) |
| `SEQUENTIAL` | Agents run in order, state flows through each | Pipelines with dependencies |
| `ROUTED` | Dispatch to a subset of agents by name | Conditional routing |

```python
from moa import DispatchMode

# All agents in parallel (default)
orchestrator = MoaOrchestrator(
    agents={...},
    compressor=...,
    dispatch_mode=DispatchMode.PARALLEL,
)

# Sequential pipeline (agent A → agent B → agent C)
orchestrator = MoaOrchestrator(
    agents={...},
    compressor=...,
    dispatch_mode=DispatchMode.SEQUENTIAL,
)

# Run specific agents only
result = await orchestrator.run("task", selected_agents=["finance", "market"])
```

### 3. Custom Compressor

Choose from 4 compressors provided by `agentstate`:

| Compressor | Strategy | When to use |
|-----------|----------|-------------|
| `LLMCompressor` | LLM summarizes into structured JSON | Long outputs, need accuracy |
| `TruncationCompressor` | Truncates to N chars | Short outputs, zero cost |
| `NoopCompressor` | Appends raw text to facts | Debugging, full transparency |
| `HybridCompressor` | LLM for long, truncation for short | Best of both |

```python
from agentstate import LLMCompressor, TruncationCompressor, NoopCompressor

# LLM-based compression (accurate but costs tokens)
compressor = LLMCompressor(llm_func=my_llm)

# Truncation-based (free but loses nuance)
compressor = TruncationCompressor(max_chars=500)

# Your own compressor (implement BaseCompressor)
class MyCompressor(BaseCompressor):
    async def compress(self, agent_name, raw_output, state):
        # Custom logic here
        return state.merge(facts=state.facts + [raw_output[:200]])
```

### 4. Custom Synthesis

The synthesis step performs 3 operations, each customizable:

- **Fact-checking**: detects contradictions between specialists
- **Hypothesis generation**: creates competing scenarios
- **Best answer selection**: picks the strongest hypothesis

All three use the `synthesis_llm` function you provide. You can inject any LLM:

```python
from agentstate import OpenAIProvider

provider = OpenAIProvider(
    api_key="sk-...",
    model="deepseek-chat",
    base_url="https://api.deepseek.com",
)

orchestrator = MoaOrchestrator(
    agents={...},
    compressor=...,
    synthesis_llm=provider,       # Your LLM drives synthesis
)
```

To customize how synthesis works, subclass `SynthesisEngine`:

```python
from moa import SynthesisEngine

class CustomSynthesis(SynthesisEngine):
    async def _generate_hypotheses(self, task, state, contradictions):
        # Generate 5 hypotheses instead of 3
        # Or use a different prompt structure
        return [...]

    async def _select_best(self, task, state, hypotheses):
        # Custom ranking logic (e.g., weighted scoring)
        return "My custom final answer"
```

### 5. Custom State Schema

Every agent's output is compressed into an `agentstate.State` object. The `meta` field is a free-form dict for any domain data:

```python
from agentstate import State

class CustomState(State):
    @property
    def product_id(self) -> str | None:
        return self.meta.get("product_id")

    @property
    def risk_score(self) -> float | None:
        return self.meta.get("risk_score")
```

Or just use `meta` directly:

```python
result = await orchestrator.run("Analyze product")
product_data = result.meta.get("product", {})
risk_level = result.meta.get("risk_score", 0)
```

### 6. Custom Pipelines for Different Domains

Since everything is pluggable, you can create different pipeline configurations for each use case:

```python
# Finance pipeline
finance_pipe = MoaOrchestrator(
    agents={"macro": MacroAnalyst(), "micro": MicroAnalyst(), "risk": RiskAnalyst()},
    compressor=LLMCompressor(llm_func=provider),
    synthesis_llm=provider,
)

# Medical pipeline
medical_pipe = MoaOrchestrator(
    agents={"symptoms": SymptomAnalyst(), "medication": MedicationAnalyst(), "lifestyle": LifestyleAnalyst()},
    compressor=TruncationCompressor(max_chars=300),
    synthesis_llm=provider,
)

# Technical pipeline
tech_pipe = MoaOrchestrator(
    agents={"frontend": FrontendAnalyst(), "backend": BackendAnalyst(), "infra": InfraAnalyst()},
    compressor=HybridCompressor(...),
    synthesis_llm=provider,
)
```

## Examples

```bash
# 1. Basic MOA with custom agents (no API key needed)
python examples/01_quickstart.py

# 2. With real DeepSeek / Gemini LLM
export DEEPSEEK_API_KEY="sk-..."
python examples/02_with_llm.py

# 3. Custom domain (medical consultation scenario)
python examples/03_custom_domain.py
```

## Use Cases

- **Product launch analysis** — parallel market + finance + tech feasibility
- **Risk assessment** — multiple agents analyze different risk dimensions
- **Research synthesis** — cross-reference findings from multiple sources
- **Medical consultation** — symptoms, medication, lifestyle in parallel
- **Legal review** — contract, compliance, jurisdiction specialists
- **Code review** — security, performance, maintainability specialists
- **Any domain** — you define the agents, the pattern stays the same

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
