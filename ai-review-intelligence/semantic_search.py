"""
Semantic search functionality using Endee vector database.

This module provides functions to:
1. Convert queries to embeddings
2. Search Endee for similar reviews
3. Filter by product_id
4. Return top-k most similar reviews
"""

import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional

import json
import os


class SemanticSearchEngine:
    """Semantic search engine with Endee integration and and in-memory fallback."""
    
    def __init__(self, index_name: str = "product_reviews", model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the semantic search engine.
        
        Args:
            index_name: Name of the Endee index
            model_name: Name of the sentence transformer model
        """
        self.index_name = index_name
        self.model_name = model_name
        self.use_fallback = False
        self.local_storage_path = os.path.join(os.path.dirname(__file__), ".product_reviews_storage.json")
        
        # Initialize embedding model
        print(f"Loading embedding model: {model_name}...")
        self.embedding_model = SentenceTransformer(model_name)
        
        # Initialize Endee client and get index
        print(f"Connecting to Endee server at index: {index_name}...")
        try:
            from endee import Endee
            token = os.getenv("NDD_AUTH_TOKEN", "prism_secret_token")
            self.endee_client = Endee(token=token)
            self.index = self.endee_client.get_index(index_name)
            print("Successfully connected to Endee server")
        except Exception as e:
            print(f"WARNING: Cannot connect to Endee server. Error: {str(e)}")
            print("Attempting to use in-memory fallback from local storage...")
            
            if os.path.exists(self.local_storage_path):
                try:
                    with open(self.local_storage_path, 'r') as f:
                        data = json.load(f)
                        self.local_vectors = data.get('vectors', {})
                        self.local_metadata = data.get('metadata', {})
                    
                    if self.local_vectors:
                        self.use_fallback = True
                        print(f"Successfully loaded {len(self.local_vectors)} reviews from local storage fallback.")
                    else:
                        print("ERROR: Local storage is empty.")
                except Exception as fallback_err:
                    print(f"ERROR: Failed to load local storage: {str(fallback_err)}")
            else:
                print(f"ERROR: Local storage file not found at {self.local_storage_path}")

            if not self.use_fallback:
                error_msg = f"""
                CRITICAL ERROR: Cannot connect to Endee and local fallback failed!
                
                Please ensure either:
                1. Endee server is running on localhost:8080
                2. Data is ingested and .product_reviews_storage.json exists
                """
                raise ConnectionError(error_msg) from e
        
        print("Semantic search engine initialized" + (" (using in-memory fallback)" if self.use_fallback else ""))
    
    
    def query_to_embedding(self, query: str) -> np.ndarray:
        """
        Convert a text query to an embedding vector.
        
        Args:
            query: Text query string
            
        Returns:
            Embedding vector as numpy array
        """
        embedding = self.embedding_model.encode(query, show_progress_bar=False)
        return embedding
    
    
    def expand_query(self, query: str) -> str:
        """
        Expand short queries to improve semantic matching.
        
        Args:
            query: Original query
            
        Returns:
            Expanded query for better matching
        """
        query_lower = query.lower().strip()
        
        # Common query expansions
        expansions = {
            'how long': 'how long does it last durability lifespan',
            'will work': 'will it work reliability performance functionality',
            'worth buying': 'worth buying value for money recommendation',
            'good': 'good quality performance features',
            'bad': 'bad problems issues complaints',
            'durable': 'durable durability long lasting',
            'battery': 'battery life power charging',
            'quality': 'quality build construction materials'
        }
        
        # Check if query contains any expansion keywords
        expanded_parts = [query]
        for key, expansion in expansions.items():
            if key in query_lower:
                expanded_parts.append(expansion)
        
        return ' '.join(expanded_parts)
    
    def search_reviews(
        self,
        query: str,
        product_id: Optional[str] = None,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search for similar reviews using semantic search.
        """
        # Expand query for better matching
        expanded_query = self.expand_query(query)
        
        # Convert query to embedding
        query_embedding = self.query_to_embedding(expanded_query)
        query_vector = query_embedding.tolist()
        
        if not self.use_fallback:
            # ORIGINAL ENDEE SEARCH LOGIC
            # Search more broadly if filtering by product_id
            search_k = min(top_k * 5, 50) if product_id else top_k
            
            try:
                # Use query() instead of search()
                results = self.index.query(vector=query_vector, top_k=search_k)
            except Exception as e:
                print(f"Error during Endee query: {str(e)}")
                return []
            
            # Process and filter results
            filtered_results = []
            for result in results:
                # Endee client returns a list of dictionaries with 'id', 'meta', 'similarity', etc.
                metadata = result.get('meta', {})
                score = result.get('similarity', 0.0)
                result_id = result.get('id', '')
                
                if product_id and metadata.get('product_id') != product_id:
                    continue
                
                filtered_results.append({
                    'review_text': metadata.get('review_text', ''),
                    'product_id': metadata.get('product_id', ''),
                    'rating': metadata.get('rating', 0),
                    'similarity_score': float(score),
                    'id': str(result_id)
                })
                
                if len(filtered_results) >= top_k:
                    break
            
            return filtered_results
        
        else:
            # IN-MEMORY FALLBACK LOGIC
            print(f"Performing in-memory fallback search for query: '{query}'")
            
            # Prepare data for similarity calculation
            ids = list(self.local_vectors.keys())
            vectors = np.array([self.local_vectors[idx] for idx in ids])
            
            # Calculate cosine similarities using numpy
            # query_embedding is (384,), vectors is (N, 384)
            # Normalization
            q_norm = np.linalg.norm(query_embedding)
            v_norms = np.linalg.norm(vectors, axis=1)
            
            # Dot product
            dot_products = np.dot(vectors, query_embedding)
            
            # Cosine similarity
            similarities = dot_products / (v_norms * q_norm + 1e-9)
            
            # Combine IDs, scores, and metadata
            scored_results = []
            for i, idx in enumerate(ids):
                meta = self.local_metadata.get(idx, {})
                
                # Filter by product_id if specified
                if product_id and meta.get('product_id') != product_id:
                    continue
                    
                scored_results.append({
                    'id': idx,
                    'similarity_score': float(similarities[i]),
                    'metadata': meta
                })
            
            # Sort by similarity score descending
            scored_results.sort(key=lambda x: x['similarity_score'], reverse=True)
            
            # Format results
            formatted_results = []
            for res in scored_results[:top_k]:
                meta = res['metadata']
                formatted_results.append({
                    'review_text': meta.get('review_text', ''),
                    'product_id': meta.get('product_id', ''),
                    'rating': meta.get('rating', 0),
                    'similarity_score': float(res['similarity_score']),
                    'id': str(res['id'])
                })
            
            return formatted_results


def search_reviews(
    query: str,
    product_id: Optional[str] = None,
    top_k: int = 10,
    index_name: str = "product_reviews"
) -> List[Dict[str, Any]]:
    """
    Convenience function to search reviews.
    
    Args:
        query: User query text
        product_id: Optional product ID to filter results
        top_k: Number of top results to return
        index_name: Name of the Endee index
        
    Returns:
        List of dictionaries containing review information and similarity scores
    """
    # Initialize search engine (consider caching this in production)
    search_engine = SemanticSearchEngine(index_name=index_name)
    
    # Perform search
    results = search_engine.search_reviews(query, product_id, top_k)
    
    return results


if __name__ == "__main__":
    # Example usage
    print("Testing semantic search...")
    
    # Test queries
    test_queries = [
        "What are common issues with this product?",
        "Is this product worth buying?",
        "What do users like most?"
    ]
    
    search_engine = SemanticSearchEngine()
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        results = search_engine.search_reviews(query, top_k=3)
        
        for i, result in enumerate(results, 1):
            print(f"\n  Result {i}:")
            print(f"    Product ID: {result['product_id']}")
            print(f"    Rating: {result['rating']}")
            print(f"    Similarity: {result['similarity_score']:.4f}")
            print(f"    Review: {result['review_text'][:100]}...")
