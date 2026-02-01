import requests
import json
import os
from typing import List, Dict, Any, Optional

class EndeeClient:
    def __init__(self, base_url: str = "http://localhost:8080", auth_token: Optional[str] = None):
        self.base_url = base_url.rstrip('/')
        self.headers = {
            "Content-Type": "application/json"
        }
        if auth_token:
            self.headers["Authorization"] = auth_token

    def list_indices(self) -> List[str]:
        response = requests.get(f"{self.base_url}/api/v1/index/list", headers=self.headers)
        response.raise_for_status()
        return response.json()

    def create_index(self, index_name: str, dimension: int, metric: str = "cosine") -> Dict[str, Any]:
        payload = {
            "name": index_name,
            "dimension": dimension,
            "metric": metric
        }
        # Note: Guessed endpoint based on research, common pattern is /api/v1/index/create
        response = requests.post(f"{self.base_url}/api/v1/index/create", headers=self.headers, json=payload)
        response.raise_for_status()
        return response.json()

    def upsert(self, index_name: str, vectors: List[Dict[str, Any]]) -> Dict[str, Any]:
        # Format: [{"id": "1", "vector": [...], "metadata": {...}}]
        payload = {
            "vectors": vectors
        }
        response = requests.post(f"{self.base_url}/api/v1/index/{index_name}/insert", headers=self.headers, json=payload)
        response.raise_for_status()
        return response.json()

    def query(self, index_name: str, vector: List[float], top_k: int = 5, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        payload = {
            "vector": vector,
            "top_k": top_k
        }
        if filters:
            payload["filters"] = filters
            
        response = requests.post(f"{self.base_url}/api/v1/index/{index_name}/query", headers=self.headers, json=payload)
        response.raise_for_status()
        return response.json()

    def delete_index(self, index_name: str) -> Dict[str, Any]:
        response = requests.delete(f"{self.base_url}/api/v1/index/{index_name}", headers=self.headers)
        response.raise_for_status()
        return response.json()
