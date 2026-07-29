from schemas.messages import RouterResultPayload
from utils.llm_client import LLMClientWrapper

class RouterAgent:
    """
    AGENTIC PATTERN 1: Router Pattern
    Evaluates incoming user query and routes it to the appropriate specialist agent
    and sub-task execution path using ultra-fast Groq Llama-3.1-8B.
    """
    def __init__(self, llm_client: LLMClientWrapper = None):
        self.llm_client = llm_client or LLMClientWrapper()

    def route(self, question: str) -> RouterResultPayload:
        q_lower = question.lower()
        
        system_prompt = (
            "You are a intent classification router for a Plant Care Agentic AI system. "
            "Classify the user's question into exactly ONE of these categories: "
            "1. disease (symptoms, yellow leaves, spots, fungal rot, pests, insects)\n"
            "2. watering_sunlight (irrigation, watering frequency, sunlight, light levels)\n"
            "3. fertilizer_soil (NPK, compost, soil pH, organic manure, nutrients)\n"
            "4. general (general plant identification or general care)\n"
            "Return only the category name in lowercase."
        )

        prompt = f"User Question: '{question}'\nCategory:"
        
        raw_category, model_used = self.llm_client.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            preferred_provider="groq"
        )
        
        disease_keywords = ["disease", "spot", "yellow", "pest", "rot", "blast", "blight", "fungus", "virus", "wilt", "curl", "mildew", "canker", "insect"]
        if "disease" in raw_category.lower() or any(k in q_lower for k in disease_keywords):
            category = "disease"

        elif "water" in q_lower or "light" in q_lower or "sun" in q_lower or "dry" in q_lower:
            category = "watering_sunlight"
        elif "fertilizer" in q_lower or "soil" in q_lower or "npk" in q_lower or "compost" in q_lower or "manure" in q_lower:
            category = "fertilizer_soil"

        assigned_agent = "DiseaseAgent" if category == "disease" else "KnowledgeAgent"
        
        return RouterResultPayload(
            user_question=question,
            category=category,
            confidence=0.95,
            reasoning=f"Question contains keywords/intent matching category '{category}'. Routed to {assigned_agent}.",
            assigned_agent=assigned_agent,
            suggested_model=model_used
        )