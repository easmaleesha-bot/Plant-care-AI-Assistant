from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class AgentMessage:
    """
    Structured message exchanged between agents in the agentic system.
    """
    sender: str
    receiver: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class UserQueryPayload:
    user_question: str
    session_id: str = "default_session"

@dataclass
class RouterResultPayload:
    user_question: str
    category: str  # disease, watering_sunlight, fertilizer_soil, general
    confidence: float
    reasoning: str
    assigned_agent: str
    suggested_model: str

@dataclass
class RetrievalPayload:
    query: str
    category: str
    context_text: str
    sources: List[str]
    retrieval_scores: List[float]

@dataclass
class DraftAnswerPayload:
    user_question: str
    category: str
    draft_response: str
    sources_used: List[str]
    model_used: str

@dataclass
class ReflectionPayload:
    approved: bool
    quality_score: float
    critique_feedback: str
    refined_answer: Optional[str] = None
