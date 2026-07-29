import os
import pickle
import numpy as np
from rag.loader import load_corpus_documents, DocumentChunk
from rag.embeddings import HuggingFaceEmbedder

class VectorStoreManager:
    """
    Manages FAISS / Cosine vector store index building, persistent storage, and search.
    """
    def __init__(self, index_dir: str = "vector_db"):
        self.index_dir = index_dir
        self.embedder = HuggingFaceEmbedder()
        self.chunks: list[DocumentChunk] = []
        self.embeddings: np.ndarray = None
        self.faiss_index = None
        
    def build_or_load_index(self, force_rebuild: bool = False):
        index_file = os.path.join(self.index_dir, "index.pkl")
        
        if not force_rebuild and os.path.exists(index_file):
            try:
                with open(index_file, "rb") as f:
                    data = pickle.load(f)
                    self.chunks = data["chunks"]
                    self.embeddings = data["embeddings"]
                    print(f"[VectorStore] Successfully loaded index with {len(self.chunks)} chunks.")
                    return
            except Exception as e:
                print(f"[VectorStore] Could not load saved index: {e}. Rebuilding...")

        # Rebuild Index
        print("[VectorStore] Indexing domain knowledge base from data/corpus...")
        self.chunks = load_corpus_documents()
        if not self.chunks:
            print("[VectorStore] Warning: No documents found in data/corpus!")
            return

        texts = [chunk.content for chunk in self.chunks]
        self.embeddings = self.embedder.embed_texts(texts)

        # Attempt to create FAISS index if installed
        try:
            import faiss
            dim = self.embeddings.shape[1]
            self.faiss_index = faiss.IndexFlatIP(dim)
            # Normalize embeddings for Inner Product (Cosine Similarity)
            faiss.normalize_L2(self.embeddings)
            self.faiss_index.add(self.embeddings)
            print(f"[VectorStore] FAISS index built with {self.faiss_index.ntotal} vectors.")
        except Exception as e:
            print(f"[VectorStore] FAISS not available, using NumPy similarity search: {e}")

        # Save to disk
        os.makedirs(self.index_dir, exist_ok=True)
        with open(index_file, "wb") as f:
            pickle.dump({"chunks": self.chunks, "embeddings": self.embeddings}, f)

    def similarity_search(self, query: str, top_k: int = 3) -> list[dict]:
        if not self.chunks or self.embeddings is None:
            self.build_or_load_index()

        if not self.chunks:
            return []

        query_vec = self.embedder.embed_query(query)

        # Keyword matching boost for domain precision
        scores = []
        query_words = set(query.lower().split())

        for idx, chunk in enumerate(self.chunks):
            # Base cosine similarity calculation
            vec = self.embeddings[idx]
            cos_sim = float(np.dot(query_vec, vec) / (np.linalg.norm(query_vec) * np.linalg.norm(vec) + 1e-8))

            # Domain keyword match bonus
            chunk_words = set(chunk.content.lower().split())
            overlap_count = len(query_words.intersection(chunk_words))
            keyword_bonus = (overlap_count / max(len(query_words), 1)) * 0.4
            
            final_score = cos_sim + keyword_bonus
            scores.append((final_score, chunk))

        # Sort by final score descending
        scores.sort(key=lambda x: x[0], reverse=True)

        results = []
        for score, chunk in scores[:top_k]:
            results.append({
                "content": chunk.content,
                "source": chunk.source,
                "score": round(float(score), 4)
            })

        return results
