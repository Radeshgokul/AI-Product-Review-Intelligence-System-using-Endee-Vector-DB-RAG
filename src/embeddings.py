from sentence_transformers import SentenceTransformer
from typing import List

class EmbeddingEngine:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initializes the embedding model. 
        all-MiniLM-L6-v2 produces 384-dimensional vectors.
        """
        self.model = SentenceTransformer(model_name)
        self.dimension = 384

    def encode(self, texts: List[str]) -> List[List[float]]:
        embeddings = self.model.encode(texts)
        return embeddings.tolist()

    def encode_query(self, query: str) -> List[float]:
        return self.model.encode([query])[0].tolist()
