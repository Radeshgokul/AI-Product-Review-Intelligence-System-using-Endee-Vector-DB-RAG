"""
Streamlit UI for AI Product Review Intelligence System.

Clean, simple interface using native Streamlit components.
"""

import streamlit as st
import pandas as pd
from semantic_search import SemanticSearchEngine
from rag_engine import RAGEngine
import os
import re


# Page configuration
st.set_page_config(
    page_title="AI Product Review Intelligence",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)


@st.cache_resource
def initialize_search_engine():
    """Initialize and cache the semantic search engine."""
    return SemanticSearchEngine()


@st.cache_resource
def initialize_rag_engine():
    """Initialize and cache the RAG engine."""
    return RAGEngine()


def load_products():
    """Load products with names from the reviews CSV."""
    try:
        # Get path relative to the script
        current_dir = os.path.dirname(os.path.abspath(__file__))
        csv_path = os.path.join(current_dir, "data", "reviews.csv")
        df = pd.read_csv(csv_path)
        if 'product_name' in df.columns:
            products = df[['product_id', 'product_name']].drop_duplicates()
            product_options = {f"{row['product_name']} ({row['product_id']})": row['product_id'] 
                              for _, row in products.iterrows()}
            return product_options, sorted(df['product_id'].unique().tolist())
        else:
            product_ids = sorted(df['product_id'].unique().tolist())
            product_options = {pid: pid for pid in product_ids}
            return product_options, product_ids
    except Exception as e:
        st.error(f"Error loading products: {str(e)}")
        fallback = ["PROD001", "PROD002", "PROD003", "PROD004", "PROD005"]
        return {pid: pid for pid in fallback}, fallback


def display_review_simple(review: dict, index: int):
    """Display a review using Streamlit's native components."""
    rating = review.get('rating', 0)
    similarity = review.get('similarity_score', 0.0)
    review_text = review.get('review_text', 'No review text available')
    
    # Create stars
    stars = '⭐' * rating + '☆' * (5 - rating)
    
    # Color based on rating
    if rating >= 4:
        border_color = "🟢"
        rating_color = "success"
    elif rating <= 2:
        border_color = "🔴"
        rating_color = "error"
    else:
        border_color = "🟡"
        rating_color = "warning"
    
    with st.container():
        col1, col2 = st.columns([1, 20])
        with col1:
            st.write(border_color)
        with col2:
            st.markdown(f"**Review #{index}** | Rating: {stars} ({rating}/5) | Similarity: {similarity:.3f}")
            st.markdown(f"_{review_text}_")
            st.divider()


def parse_insights(insights_text: str):
    """Parse insights text into sections."""
    sections = {}
    current_section = None
    current_content = []
    
    lines = insights_text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Check if it's a header (starts with ##)
        if line.startswith('##'):
            # Save previous section
            if current_section:
                sections[current_section] = '\n'.join(current_content).strip()
            
            # Start new section
            current_section = line.replace('##', '').strip()
            current_content = []
        else:
            if current_section:
                current_content.append(line)
    
    # Save last section
    if current_section:
        sections[current_section] = '\n'.join(current_content).strip()
    
    return sections


def main():
    """Main Streamlit application."""
    
    # Initialize session state
    if 'query' not in st.session_state:
        st.session_state.query = ""
    
    # Header
    st.title("🔍 AI Product Review Intelligence System")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        api_key = st.text_input(
            "OpenAI API Key (Optional)",
            type="password",
            help="Enter your OpenAI API key for enhanced insights"
        )
        
        if api_key:
            os.environ["OPENAI_API_KEY"] = api_key
            st.success("API key set!")
        else:
            st.info("Using placeholder mode")
        
        st.markdown("---")
        st.markdown("### 📊 System Info")
        st.caption("""
        - Endee Vector Database
        - Semantic Search
        - RAG Engine
        - AI Recommendations
        """)
    
    # Main content
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("📝 Query Input")
        
        # Load products
        product_options, product_ids = load_products()
        
        # Product selection
        selected_product_display = st.selectbox(
            "Select Product",
            options=list(product_options.keys()),
            help="Choose a product to analyze"
        )
        selected_product = product_options[selected_product_display]
        
        # Query input
        query = st.text_area(
            "Enter your question",
            height=100,
            value=st.session_state.get('query', ''),
            placeholder="Example: What are common issues with this product?",
            help="Ask questions about the product reviews"
        )
        
        # Search button
        search_button = st.button("🔍 Search & Analyze", type="primary", use_container_width=True)
        
        # Example queries
        st.markdown("### 💡 Example Queries")
        example_queries = [
            "What are common issues with this product?",
            "Is this product worth buying?",
            "What do users like most?",
            "Suggest better alternatives",
            "What improvements should the seller make?"
        ]
        
        for example in example_queries:
            if st.button(example, key=f"example_{example}", use_container_width=True):
                st.session_state.query = example
                st.rerun()
    
    with col2:
        st.subheader("📊 Results")
        
        # Update session state if button clicked
        if search_button:
            st.session_state.query = query
        
        current_query = st.session_state.get('query', query) if 'query' in st.session_state else query
        
        if (search_button or current_query) and current_query:
            # Initialize engines
            with st.spinner("Initializing search engine..."):
                search_engine = initialize_search_engine()
            
            # Perform semantic search
            with st.spinner("Searching reviews..."):
                try:
                    retrieved_reviews = search_engine.search_reviews(
                        query=current_query,
                        product_id=selected_product,
                        top_k=10
                    )
                except Exception as e:
                    st.error(f"Error during search: {str(e)}")
                    st.info("Make sure the data is ingested. Run ingest_to_endee.py first.")
                    retrieved_reviews = []
            
            # If no results, try without product filter
            if not retrieved_reviews and selected_product:
                with st.spinner("Searching all products..."):
                    try:
                        retrieved_reviews = search_engine.search_reviews(
                            query=current_query,
                            product_id=None,  # Search all products
                            top_k=10
                        )
                        if retrieved_reviews:
                            st.info(f"Found {len(retrieved_reviews)} reviews across all products. Showing results for: {retrieved_reviews[0].get('product_id', 'various products')}")
                    except Exception:
                        pass
            
            if retrieved_reviews:
                # Display retrieved reviews
                st.markdown("### 🔍 Retrieved Reviews")
                st.success(f"Found {len(retrieved_reviews)} relevant reviews")
                
                for idx, review in enumerate(retrieved_reviews, 1):
                    display_review_simple(review, idx)
                
                # Generate insights using RAG
                st.markdown("### 🤖 AI Insights & Recommendations")
                
                with st.spinner("Generating insights with RAG..."):
                    try:
                        rag_engine = initialize_rag_engine()
                        insights = rag_engine.generate_insights(current_query, retrieved_reviews)
                        
                        # Parse and display insights using native Streamlit components
                        insights_sections = parse_insights(insights)
                        
                        # Display each section in an expander or container
                        for section_name, section_content in insights_sections.items():
                            with st.expander(f"📋 {section_name}", expanded=True):
                                st.markdown(section_content)
                        
                    except Exception as e:
                        st.error(f"Error generating insights: {str(e)}")
                        st.info("Make sure OpenAI API key is configured in the sidebar for full functionality.")
            
            else:
                st.warning("No reviews found. Please try a different query or make sure the data is ingested.")
        
        else:
            # Welcome message
            st.info("👈 Select a product and enter a query to get started!")
            
            st.markdown("""
            ### How to use:
            1. **Select a product** from the dropdown
            2. **Enter your question** about the product
            3. **Click "Search & Analyze"**
            4. **View retrieved reviews** and AI-generated insights
            
            ### Features:
            - **Semantic Search**: Find reviews similar to your query
            - **RAG Analysis**: Get comprehensive insights from reviews
            - **Recommendations**: Buy/avoid suggestions and improvement tips
            - **Alternative Products**: Suggestions based on positive reviews
            """)


if __name__ == "__main__":
    main()
