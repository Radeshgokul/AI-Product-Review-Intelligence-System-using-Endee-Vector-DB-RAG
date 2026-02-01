"""Quick test script to verify all components work."""
import sys
import os

print("=" * 60)
print("Testing AI Product Review Intelligence System")
print("=" * 60)

# Test 1: Semantic Search
print("\n[1/3] Testing Semantic Search...")
try:
    from semantic_search import SemanticSearchEngine
    engine = SemanticSearchEngine()
    results = engine.search_reviews("What are common issues with this product?", top_k=3)
    print(f"[OK] Semantic search working! Found {len(results)} results")
    if results:
        print(f"  Sample: {results[0]['review_text'][:60]}...")
except Exception as e:
    print(f"[ERROR] Semantic search error: {e}")
    sys.exit(1)

# Test 2: RAG Engine
print("\n[2/3] Testing RAG Engine...")
try:
    from rag_engine import RAGEngine
    sample_reviews = [
        {'review_text': 'Great product! Works perfectly.', 'rating': 5, 'product_id': 'PROD001'},
        {'review_text': 'Stopped working after 2 months.', 'rating': 2, 'product_id': 'PROD001'}
    ]
    rag = RAGEngine()
    insights = rag.generate_insights("Is this product worth buying?", sample_reviews)
    print("[OK] RAG engine working!")
    print(f"  Generated {len(insights)} characters of insights")
except Exception as e:
    print(f"[ERROR] RAG engine error: {e}")
    sys.exit(1)

# Test 3: Full Pipeline
print("\n[3/3] Testing Full Pipeline...")
try:
    from semantic_search import SemanticSearchEngine
    from rag_engine import RAGEngine
    
    search_engine = SemanticSearchEngine()
    rag_engine = RAGEngine()
    
    query = "What do users like most?"
    reviews = search_engine.search_reviews(query, top_k=5)
    
    if reviews:
        insights = rag_engine.generate_insights(query, reviews)
        print("[OK] Full pipeline working!")
        print(f"  Retrieved {len(reviews)} reviews")
        print(f"  Generated insights successfully")
    else:
        print("[WARNING] No reviews found (data may not be ingested)")
except Exception as e:
    print(f"[ERROR] Pipeline error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("[SUCCESS] All tests passed! System is ready to use.")
print("=" * 60)
print("\nTo start the Streamlit app, run:")
print("  streamlit run app.py")
