from agents.router_agent import RouterAgent
from agents.disease_agent import DiseaseAgent
from agents.knowledge_agent import KnowledgeAgent
from agents.retrieval_agent import RetrievalAgent
from agents.answer_agent import AnswerAgent
from agents.reflection_agent import ReflectionAgent
from utils.llm_client import LLMClientWrapper

class AgenticOrchestrator:
    """
    Main Agent-to-Agent Workflow Orchestrator coordinating structured message passing across:
    RouterAgent -> Specialist Agent (Disease/Knowledge) -> RetrievalAgent -> AnswerAgent -> ReflectionAgent
    """
    def __init__(self, llm_client: LLMClientWrapper = None):
        self.llm_client = llm_client or LLMClientWrapper()
        self.router = RouterAgent(self.llm_client)
        self.disease_agent = DiseaseAgent()
        self.knowledge_agent = KnowledgeAgent()
        self.retrieval_agent = RetrievalAgent()
        self.answer_agent = AnswerAgent(self.llm_client)
        self.reflection_agent = ReflectionAgent(self.llm_client)

    def run_pipeline(self, question: str, callback=None) -> dict:
        """
        Executes the full multi-agent pipeline and returns complete execution telemetry.
        """
        workflow_steps = []

        def log_step(step_name: str, detail: str, agent_name: str):
            info = {"step": step_name, "detail": detail, "agent": agent_name}
            workflow_steps.append(info)
            if callback:
                callback(info)

        # Step 1: Router Agent (Pattern 1: Intent Routing)
        log_step("1. Intent Routing", "Classifying user query category...", "RouterAgent")
        route_result = self.router.route(question)
        log_step("1. Intent Routing Complete", f"Category: '{route_result.category}' | Assigned: {route_result.assigned_agent}", "RouterAgent")

        # Step 2: Specialist Agent Dispatch
        if route_result.category == "disease":
            log_step("2. Disease Analysis", "Processing leaf symptoms & pathology indicators...", "DiseaseAgent")
            specialist_info = self.disease_agent.process_symptoms(question)
        else:
            log_step("2. Agronomy Analysis", f"Formulating horticultural strategy for '{route_result.category}'...", "KnowledgeAgent")
            specialist_info = self.knowledge_agent.process_agronomy(question, route_result.category)

        # Step 3: Retrieval Agent (Pattern 2: Tool-Use / RAG)
        log_step("3. RAG Retrieval", "Querying FAISS vector store over 25+ domain docs...", "RetrievalAgent")
        retrieval_result = self.retrieval_agent.retrieve(question, category=route_result.category)
        log_step("3. RAG Retrieval Complete", f"Retrieved {len(retrieval_result.sources)} sources: {', '.join(retrieval_result.sources)}", "RetrievalAgent")

        # Step 4: Answer Agent (Deep Reasoning Synthesis)
        log_step("4. Answer Synthesis", "Synthesizing domain recommendation using reasoning LLM...", "AnswerAgent")
        draft_result = self.answer_agent.generate_answer(retrieval_result)
        log_step("4. Answer Synthesis Complete", f"Draft generated via provider: {draft_result.model_used}", "AnswerAgent")

        # Step 5: Reflection Agent (Pattern 3: Self-Critique & Review)
        log_step("5. Reflection Review", "Evaluating answer quality, completeness & pesticide safety...", "ReflectionAgent")
        reflection_result = self.reflection_agent.review(draft_result)
        log_step("5. Reflection Complete", f"Approved: {reflection_result.approved} | Quality Score: {reflection_result.quality_score}", "ReflectionAgent")

        final_response = reflection_result.refined_answer or draft_result.draft_response

        return {
            "question": question,
            "category": route_result.category,
            "router_result": route_result,
            "retrieval_result": retrieval_result,
            "draft_result": draft_result,
            "reflection_result": reflection_result,
            "final_answer": final_response,
            "workflow_steps": workflow_steps,
            "sources": retrieval_result.sources,
            "models_used": {
                "router_model": route_result.suggested_model,
                "synthesis_model": draft_result.model_used
            }
        }
