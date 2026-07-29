from schemas.messages import RetrievalPayload, DraftAnswerPayload
from utils.llm_client import LLMClientWrapper

class AnswerAgent:
    """
    Synthesis Agent using OpenRouter / Groq high-capacity LLM (llama-3.3-70b or claude-3.5-sonnet).
    Synthesizes retrieved RAG context into a comprehensive, professional recommendation.
    """
    def __init__(self, llm_client: LLMClientWrapper = None):
        self.llm_client = llm_client or LLMClientWrapper()

    def generate_answer(self, retrieval_payload: RetrievalPayload) -> DraftAnswerPayload:
        system_prompt = (
            "You are a Senior Agricultural Scientist & Plant Care Expert. "
            "Using ONLY the retrieved domain context provided below, give a clear, actionable, "
            "and scientifically accurate answer to the user's plant care query. "
            "Structure your response with clear Markdown headers, bullet points for steps, "
            "and safety warnings where appropriate."
        )

        prompt = (
            f"User Question: {retrieval_payload.query}\n"
            f"Query Category: {retrieval_payload.category}\n\n"
            f"--- RETRIEVED DOMAIN CONTEXT ---\n"
            f"{retrieval_payload.context_text}\n"
            f"---------------------------------\n\n"
            f"Please write a complete, step-by-step advisory response based on the context above."
        )

        response_text, model_used = self.llm_client.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            preferred_provider="openrouter"
        )

        return DraftAnswerPayload(
            user_question=retrieval_payload.query,
            category=retrieval_payload.category,
            draft_response=response_text,
            sources_used=retrieval_payload.sources,
            model_used=model_used
        )