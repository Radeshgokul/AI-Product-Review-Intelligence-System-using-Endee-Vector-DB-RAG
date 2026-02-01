import os
import google.generativeai as genai
from typing import List, Dict, Any
from .endee_client import EndeeClient
from .embeddings import EmbeddingEngine

class RAGEngine:
    def __init__(self, index_name: str = "prism_docs"):
        self.index_name = index_name
        self.client = EndeeClient(
            base_url=os.getenv("ENDEE_URL", "http://localhost:8080"),
            auth_token=os.getenv("ENDEE_TOKEN", "prism_secret_token")
        )
        self.embedder = EmbeddingEngine()
        
        # Configure Gemini
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None

    def initialize_index(self):
        try:
            indices = self.client.list_indices()
            if self.index_name not in indices:
                self.client.create_index(self.index_name, self.embedder.dimension)
        except Exception as e:
            print(f"Error initializing index: {e}")

    def add_documents(self, documents: List[Dict[str, str]]):
        """
        Expects a list of dicts: [{"id": "...", "text": "...", "metadata": {...}}]
        """
        texts = [doc["text"] for doc in documents]
        vectors = self.embedder.encode(texts)
        
        endee_payload = []
        for i, doc in enumerate(documents):
            endee_payload.append({
                "id": doc.get("id", str(hash(doc["text"]))),
                "vector": vectors[i],
                "metadata": {**doc.get("metadata", {}), "text": doc["text"]}
            })
        
        return self.client.upsert(self.index_name, endee_payload)

    def query(self, prompt: str, top_k: int = 3) -> Dict[str, Any]:
        # 1. Embed query
        query_vector = self.embedder.encode_query(prompt)
        
        # 2. Retrieve context from Endee
        results = self.client.query(self.index_name, query_vector, top_k=top_k)
        
        context = "\n---\n".join([res["metadata"]["text"] for res in results if "metadata" in res and "text" in res["metadata"]])
        
        # 3. Generate Answer with Gemini
        system_prompt = f"""
        You are Prism Insight, an AI assistant powered by Endee Vector Database.
        Use the following retrieved context to answer the user's question. 
        If the context doesn't contain the answer, say you don't know based on the provided information.
        
        Context:
        {context}
        """
        
        if self.model:
            response = self.model.generate_content([system_prompt, prompt])
            answer = response.text
        else:
            answer = "Gemini API Key not configured. Retrieved context only: " + context

        return {
            "answer": answer,
            "context": results
        }
