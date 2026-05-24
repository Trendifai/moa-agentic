"""
Example 3: Custom Domain

Shows how to use MOA with specialized domain agents.
This example simulates a medical consultation scenario.
"""
import asyncio
import json
from agentstate import State, BaseAgent, LLMCompressor, OpenAIProvider
from moa import MoaOrchestrator, DispatchMode


class SymptomAnalyst(BaseAgent):
    def __init__(self):
        super().__init__("SymptomAnalyst")

    async def run(self, task: str, state: State) -> str:
        return (
            "Patient reports: persistent cough (3 weeks), low-grade fever (37.8C), "
            "fatigue, mild chest discomfort. No shortness of breath. "
            "Symptoms suggest possible upper respiratory infection or allergy. "
            "Red flags: none identified. Recommend basic blood work and chest X-ray."
        )


class MedicationAnalyst(BaseAgent):
    def __init__(self):
        super().__init__("MedicationAnalyst")

    async def run(self, task: str, state: State) -> str:
        return (
            "Current medications: none reported. No known allergies. "
            "If bacterial infection confirmed: amoxicillin 500mg 3x/day for 7 days. "
            "Symptomatic relief: dextromethorphan for cough, acetaminophen for fever. "
            "Contraindications: none identified. Drug interactions: none."
        )


class LifestyleAnalyst(BaseAgent):
    def __init__(self):
        super().__init__("LifestyleAnalyst")

    async def run(self, task: str, state: State) -> str:
        return (
            "Patient lifestyle: non-smoker, occasional alcohol, sedentary desk job. "
            "Sleep quality: poor (5-6 hours/night). Stress level: moderate. "
            "Diet: high processed foods, low fruit/vegetable intake. "
            "Environmental: works in open office, possible allergen exposure. "
            "Recommend: increase sleep to 7-8 hours, improve diet quality."
        )


def medical_llm(prompt: str) -> str:
    if "Analyze these facts" in prompt:
        return '["No medical contradictions found across analyses"]'
    if "Generate 3" in prompt:
        return json.dumps([
            {"name": "Upper Respiratory Infection", "description": "Likely viral URI. Supportive care recommended.", "confidence": 0.75},
            {"name": "Environmental Allergy", "description": "Seasonal or workplace allergen trigger.", "confidence": 0.55},
            {"name": "Early Bronchitis", "description": "Possibility of developing bronchitis if untreated.", "confidence": 0.40},
        ])
    if "select" in prompt.lower() or "best" in prompt.lower():
        return "Most likely: Upper Respiratory Infection. Recommend symptomatic treatment, rest, and follow-up if symptoms persist beyond 7 days. Lifestyle improvements (sleep, diet) recommended for overall immune support. Disclaimer: this is not medical advice — consult a physician."
    return "Diagnosis and recommendations pending."


async def main():
    orchestrator = MoaOrchestrator(
        agents={
            "symptoms": SymptomAnalyst(),
            "medication": MedicationAnalyst(),
            "lifestyle": LifestyleAnalyst(),
        },
        compressor=LLMCompressor(llm_func=medical_llm),
        synthesis_llm=medical_llm,
        dispatch_mode=DispatchMode.PARALLEL,
        max_rounds=1,
    )

    result = await orchestrator.run(
        "Analyze patient case: 35-year-old with persistent cough and fatigue."
    )
    print("\n=== FINAL STATE ===")
    print(json.dumps(result.to_dict(), indent=2))
    print("\n=== HYPOTHESES ===")
    print(json.dumps(result.meta.get("hypotheses", []), indent=2))
    print("\n=== CONTRADICTIONS ===")
    print(json.dumps(result.meta.get("contradictions", []), indent=2))
    print("\n=== SELECTED ===")
    print(result.meta.get("selected", "N/A"))


if __name__ == "__main__":
    asyncio.run(main())
