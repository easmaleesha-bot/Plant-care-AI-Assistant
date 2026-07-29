from rag.vector_store import VectorStoreManager

class KnowledgeRetriever:
    """
    RAG Retriever wrapper interfacing between Retrieval Agent and VectorStoreManager.
    """
    def __init__(self):
        self.vector_store = VectorStoreManager()
        self.vector_store.build_or_load_index()

    def retrieve_context(self, query: str, top_k: int = 3) -> dict:
        """
        Retrieves top relevant chunks from vector store and formats RAG context payload.
        """
        results = self.vector_store.similarity_search(query, top_k=top_k)
        
        formatted_context = ""
        sources = []
        
        for idx, item in enumerate(results, 1):
            formatted_context += f"--- Source Document [{item['source']}] (Relevance Score: {item['score']}) ---\n"
            formatted_context += f"{item['content']}\n\n"
            if item['source'] not in sources:
                sources.append(item['source'])

        return {
            "query": query,
            "raw_results": results,
            "context_text": formatted_context.strip(),
            "sources": sources,
            "has_context": len(results) > 0
        }
