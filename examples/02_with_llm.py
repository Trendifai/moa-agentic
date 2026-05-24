"""
Example 2: MOA with Real LLM

Uses DeepSeek or Gemini as both the compressor and synthesis engine.
Set DEEPSEEK_API_KEY or GOOGLE_API_KEY as environment variable.
"""
import asyncio
import json
import os
from agentstate import State, BaseAgent, LLMCompressor, OpenAIProvider, GeminiProvider
from moa import MoaOrchestrator, DispatchMode


class ResearchAgent(BaseAgent):
    def __init__(self):
        super().__init__("ResearchAgent")

    async def run(self, task: str, state: State) -> str:
        return (
            "Quantum machine learning combines quantum computing with ML algorithms. "
            "Key advantage: speedup on specific linear algebra operations. "
            "Current limitations: qubit count and error rates restrict practical applications. "
            "Major players: IBM, Google, Rigetti focus on hybrid quantum-classical approaches. "
            "Near-term milestones: 1000+ logical qubits expected by 2027-2028."
        )


class RiskAgent(BaseAgent):
    def __init__(self):
        super().__init__("RiskAgent")

    async def run(self, task: str, state: State) -> str:
        return (
            "Risk analysis for quantum ML adoption: "
            "Technology maturity risk: HIGH (current NISQ devices limited) "
            "Competition risk: MEDIUM (big tech investing heavily) "
            "Talent risk: HIGH (shortage of quantum ML engineers) "
            "Regulatory risk: LOW (no specific quantum regulations yet) "
            "Recommended: invest in research partnerships, not direct development."
        )


async def main():
    api_key = os.getenv("DEEPSEEK_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Set DEEPSEEK_API_KEY or GOOGLE_API_KEY environment variable")
        return

    provider = OpenAIProvider(
        api_key=api_key,
        model=os.getenv("LLM_MODEL", "deepseek-chat"),
    )

    orchestrator = MoaOrchestrator(
        agents={
            "research": ResearchAgent(),
            "risk": RiskAgent(),
        },
        compressor=LLMCompressor(llm_func=provider),
        synthesis_llm=provider,
        dispatch_mode=DispatchMode.PARALLEL,
        max_rounds=1,
    )

    result = await orchestrator.run(
        "Analyze the feasibility of investing in quantum machine learning technology."
    )
    print("\n=== FINAL STATE ===")
    print(json.dumps(result.to_dict(), indent=2))
    print("\n=== HYPOTHESES ===")
    print(json.dumps(result.meta.get("hypotheses", []), indent=2))
    print("\n=== SELECTED ===\n")
    print(result.meta.get("selected", "N/A"))


if __name__ == "__main__":
    asyncio.run(main())
