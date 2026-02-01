"""
Ingest product reviews from CSV and store them in Endee vector database.

This script:
1. Loads reviews from CSV file
2. Generates embeddings using sentence-transformers
3. Stores vectors in Endee with metadata (product_id, rating, review_text)
"""

import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
import os
from typing import List, Dict, Any

# Import Endee - required, no fallback
from endee import Endee


def load_reviews(csv_path: str) -> pd.DataFrame:
    """
    Load reviews from CSV file.
    
    Args:
        csv_path: Path to the reviews CSV file
        
    Returns:
        DataFrame containing reviews
    """
    print(f"Loading reviews from {csv_path}...")
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} reviews")
    return df


def generate_embeddings(reviews: List[str], model_name: str = "all-MiniLM-L6-v2") -> np.ndarray:
    """
    Generate embeddings for review texts using sentence-transformers.
    
    Args:
        reviews: List of review texts
        model_name: Name of the sentence transformer model
        
    Returns:
        Numpy array of embeddings
    """
    print(f"Loading embedding model: {model_name}...")
    model = SentenceTransformer(model_name)
    
    print("Generating embeddings...")
    embeddings = model.encode(reviews, show_progress_bar=True)
    
    print(f"Generated {len(embeddings)} embeddings of dimension {embeddings.shape[1]}")
    return embeddings


def initialize_endee(index_name: str = "product_reviews", dimension: int = 384) -> tuple:
    """
    Initialize Endee vector database connection and get/create index.
    
    Args:
        index_name: Name of the index to create/use
        dimension: Dimension of the vectors (384 for all-MiniLM-L6-v2)
        
    Returns:
        Tuple of (Endee client instance, index object)
    """
    print(f"Initializing Endee index: {index_name}...")
    
    # Initialize Endee client - Endee server must be running
    token = os.getenv("NDD_AUTH_TOKEN", "prism_secret_token")
    try:
        endee_client = Endee(token=token)
        
        # Try to get existing index, or create new one
        try:
            index = endee_client.get_index(index_name)
            print(f"Using existing Endee index: {index_name}")
        except Exception:
            # Index doesn't exist, create it
            print(f"Creating new Endee index: {index_name} with dimension {dimension}...")
            index = endee_client.create_index(
                name=index_name,
                dimension=dimension,
                space_type="cosine"  # Cosine similarity for semantic search
            )
            print(f"Endee index created successfully")
    except Exception as e:
        error_msg = f"""
        ERROR: Cannot connect to Endee server!
        
        Endee server must be running. Please:
        1. Start Endee server (see https://github.com/EndeeLabs/endee)
        2. Ensure server is running on localhost:8080 (or set ENDEE_BASE_URL)
        3. Verify the server is accessible
        
        Installation options:
        - Docker: docker run -p 8080:8080 endeeio/endee-server:latest
        - Build from source: See https://github.com/EndeeLabs/endee
        
        Error details: {str(e)}
        """
        raise ConnectionError(error_msg) from e
    
    print("Endee initialized successfully")
    return endee_client, index


def store_vectors_in_endee(
    index,
    embeddings: np.ndarray,
    metadata: List[Dict[str, Any]]
) -> None:
    """
    Store embeddings and metadata in Endee vector database.
    
    Args:
        index: Endee index object
        embeddings: Numpy array of embeddings
        metadata: List of metadata dictionaries
    """
    print("Storing vectors in Endee...")
    
    # Convert numpy array to list of lists for Endee
    vectors = embeddings.tolist()
    
    # Prepare data for insertion
    # Endee index.upsert() method accepts a list of dictionaries
    batch = []
    for idx, (vector, meta) in enumerate(zip(vectors, metadata)):
        batch.append({
            "id": f"review_{idx}",
            "vector": vector,
            "meta": meta
        })
    
    # Send batch to Endee
    return index.upsert(batch)
    
    print(f"Successfully stored {len(vectors)} vectors in Endee")


def ingest_reviews_to_endee(csv_path: str, collection_name: str = "product_reviews") -> None:
    """
    Main function to ingest reviews from CSV to Endee.
    
    Args:
        csv_path: Path to the reviews CSV file
        collection_name: Name of the Endee collection
    """
    # Load reviews
    df = load_reviews(csv_path)
    
    # Generate embeddings
    review_texts = df['review_text'].tolist()
    embeddings = generate_embeddings(review_texts)
    
    # Prepare metadata
    metadata = []
    for _, row in df.iterrows():
        meta = {
            'product_id': row['product_id'],
            'rating': int(row['rating']),
            'review_text': row['review_text']
        }
        # Add product name if available
        if 'product_name' in row:
            meta['product_name'] = row['product_name']
        metadata.append(meta)
    
    # Initialize Endee and get/create index
    embedding_dimension = embeddings.shape[1]
    endee_client, index = initialize_endee(collection_name, embedding_dimension)
    
    # Store vectors
    store_vectors_in_endee(index, embeddings, metadata)
    
    print("\n[SUCCESS] Ingestion complete! Reviews are now stored in vector database.")


if __name__ == "__main__":
    # Path to reviews CSV - relative to this script
    current_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(current_dir, "data", "reviews.csv")
    
    # Check if file exists
    if not os.path.exists(csv_path):
        print(f"Error: {csv_path} not found!")
        exit(1)
    
    # Ingest reviews to Endee
    ingest_reviews_to_endee(csv_path)
