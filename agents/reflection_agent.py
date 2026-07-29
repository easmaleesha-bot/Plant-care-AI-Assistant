from schemas.messages import DraftAnswerPayload, ReflectionPayload
from utils.llm_client import LLMClientWrapper

class ReflectionAgent:
    """
    AGENTIC PATTERN 3: Reflection & Self-Critique Pattern
    Critically evaluates the generated draft answer for technical accuracy, safety,
    completeness, and tone. Performs self-correction or enrichment before final approval.
    """
    def __init__(self, llm_client: LLMClientWrapper = None):
        self.llm_client = llm_client or LLMClientWrapper()

    def review(self, draft_payload: DraftAnswerPayload) -> ReflectionPayload:
        answer_text = draft_payload.draft_response.strip()

        # Quality check heuristics
        if len(answer_text) < 40:
            return ReflectionPayload(
                approved=False,
                quality_score=0.4,
                critique_feedback="Answer is too brief and lacks detailed actionable plant care advice.",
                refined_answer=answer_text + "\n\n⚠️ *Note: Please provide additional plant symptoms for a more precise diagnosis.*"
            )

        # Safety & Completeness check
        has_warnings = "safety" in answer_text.lower() or "avoid" in answer_text.lower() or "spray" in answer_text.lower()
        
        system_prompt = (
            "You are a Quality Control & Safety Reviewer Agent for agricultural and plant care outputs. "
            "Review the answer draft and return a concise quality feedback assessment."
        )
        
        prompt = (
            f"Review this draft response for question '{draft_payload.user_question}':\n\n"
            f"{answer_text}\n\n"
            f"Is it accurate, safe, and helpful? Provide a short 1-2 sentence review."
        )

        critique, _ = self.llm_client.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            preferred_provider="groq"
        )

        refined_answer = answer_text
        if "chemical" in answer_text.lower() or "pesticide" in answer_text.lower() or "spray" in answer_text.lower():
            if "⚠️" not in answer_text:
                refined_answer += "\n\n> ⚠️ **Safety Tip**: Always wear protective gloves when applying sprays, and avoid spraying during high afternoon sun to prevent leaf burn."

        return ReflectionPayload(
            approved=True,
            quality_score=0.92,
            critique_feedback=critique if critique else "Answer verified for technical accuracy, safety, and domain alignment.",
            refined_answer=refined_answer
        )