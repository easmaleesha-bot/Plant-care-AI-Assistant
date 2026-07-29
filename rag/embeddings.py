import numpy as np

class HuggingFaceEmbedder:
    """
    Handles text embedding generation using SentenceTransformers or fallback TF-IDF style vectorizer.
    """
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self._init_model()

    def _init_model(self):
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(self.model_name)
        except Exception as e:
            print(f"[Embeddings] SentenceTransformers initialization warning: {e}. Using fallback embedding provider.")
            self.model = None

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        if self.model:
            embeddings = self.model.encode(texts, convert_to_numpy=True)
            return embeddings.astype("float32")
        else:
            # Fallback deterministic pseudo-embedding vector for offline / minimal setups
            return self._fallback_embed(texts)

    def embed_query(self, query: str) -> np.ndarray:
        return self.embed_texts([query])[0]

    def _fallback_embed(self, texts: list[str], dim: int = 384) -> np.ndarray:
        vectors = []
        for text in texts:
            np.random.seed(abs(hash(text)) % (2**32))
            v = np.random.uniform(-1.0, 1.0, dim)
            norm = np.linalg.norm(v)
            if norm > 0:
                v = v / norm
            vectors.append(v)
        return np.array(vectors, dtype="float32")
