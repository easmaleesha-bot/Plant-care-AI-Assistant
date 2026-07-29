from rag.retriever import KnowledgeRetriever
from schemas.messages import RetrievalPayload

class RetrievalAgent:
    """
    AGENTIC PATTERN 2: Tool-Use / RAG Retrieval Agent
    Acts as a specialized tool-calling agent that interfaces with the FAISS vector store
    to fetch relevant agronomy context and domain knowledge chunks.
    """
    def __init__(self):
        self.retriever = KnowledgeRetriever()

    def retrieve(self, query: str, category: str = "general") -> RetrievalPayload:
        """
        Executes query retrieval tool over the 25+ domain document corpus.
        """
        # Expand query with category keywords for higher vector recall
        expanded_query = f"{category} {query}"
        
        result = self.retriever.retrieve_context(expanded_query, top_k=3)
        
        scores = [item["score"] for item in result.get("raw_results", [])]
        
        return RetrievalPayload(
            query=query,
            category=category,
            context_text=result.get("context_text", ""),
            sources=result.get("sources", []),
            retrieval_scores=scores
        )