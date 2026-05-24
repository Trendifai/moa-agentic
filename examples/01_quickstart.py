"""
Example 1: MOA Quickstart

Demonstrates the core Mixture of Agents pattern:
dispatch specialists in parallel, merge results, synthesize.
"""
import asyncio
import json
from agentstate import State, BaseAgent, LLMCompressor, OpenAIProvider
from moa import MoaOrchestrator, DispatchMode


class MarketAnalyst(BaseAgent):
    def __init__(self):
        super().__init__("MarketAnalyst")

    async def run(self, task: str, state: State) -> str:
        return (
            "Market analysis: eco-friendly product segment growing 18% YoY. "
            "Three main competitors in the premium space. "
            "Average price point: EUR 45-60 per unit."
        )


class FinancialAnalyst(BaseAgent):
    def __init__(self):
        super().__init__("FinancialAnalyst")

    async def run(self, task: str, state: State) -> str:
        return (
            "Financial projection: development cost approx EUR 80K. "
            "Projected break-even at month 8. ROI estimated at 34% over 18 months. "
            "Recommended initial investment: EUR 120K."
        )


class TechnicalAnalyst(BaseAgent):
    def __init__(self):
        super().__init__("TechnicalAnalyst")

    async def run(self, task: str, state: State) -> str:
        return (
            "Technical feasibility: high. Existing infrastructure covers 70% of needs. "
            "Key gap: supply chain API integration (estimated 4 weeks). "
            "Cloud infrastructure ready for 2x scaling."
        )


def mock_synthesis_llm(prompt: str) -> str:
    if "Analyze these facts" in prompt:
        return "[]"
    if "Generate 3" in prompt:
        return json.dumps([
            {"name": "Conservative", "description": "Slow rollout, minimize risk, extended timeline", "confidence": 0.7},
            {"name": "Balanced", "description": "Standard 6-month launch plan with buffer", "confidence": 0.85},
            {"name": "Aggressive", "description": "Fast-track development, capture market early", "confidence": 0.6},
        ])
    if "select" in prompt.lower() or "best" in prompt.lower():
        return "Recommended: Balanced approach — 6-month launch with EUR 120K investment. Market conditions support steady growth with manageable risk."
    return "No synthesis available."


async def main():
    orchestrator = MoaOrchestrator(
        agents={
            "market": MarketAnalyst(),
            "finance": FinancialAnalyst(),
            "tech": TechnicalAnalyst(),
        },
        compressor=LLMCompressor(llm_func=mock_synthesis_llm),
        synthesis_llm=mock_synthesis_llm,
        dispatch_mode=DispatchMode.PARALLEL,
        max_rounds=1,
    )

    result = await orchestrator.run("Evaluate feasibility of launching a new premium product line.")
    print("\n=== FINAL STATE ===")
    print(json.dumps(result.to_dict(), indent=2))
    print("\n=== HYPOTHESES ===")
    print(json.dumps(result.meta.get("hypotheses", []), indent=2))
    print("\n=== SELECTED ===")
    print(result.meta.get("selected", "N/A"))


if __name__ == "__main__":
    asyncio.run(main())
