# 🔍 AI Product Review Intelligence System

A complete, production-ready Python application that uses **Endee Vector Database**, **RAG (Retrieval Augmented Generation)**, and **Semantic Search** to analyze product reviews and provide intelligent insights and recommendations.

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Problem Statement](#problem-statement)
- [System Architecture](#system-architecture)
- [How It Works](#how-it-works)
- [Setup Instructions](#setup-instructions)
- [Usage](#usage)
- [Example Queries](#example-queries)
- [Project Structure](#project-structure)
- [Technologies Used](#technologies-used)

---

## 🎯 Project Overview

This system solves the problem of information overload in e-commerce platforms by:

- **Storing** product reviews as vector embeddings in Endee
- **Searching** reviews semantically using natural language queries
- **Analyzing** reviews with RAG to extract key insights
- **Recommending** whether to buy/avoid products and suggesting improvements

---

## 🧠 Problem Statement

E-commerce platforms contain thousands of product reviews. Customers cannot read all reviews, and sellers cannot easily extract actionable insights. This system addresses these challenges by:

1. **For Customers**: Quickly find relevant reviews and get AI-powered recommendations
2. **For Sellers**: Identify common complaints and positive aspects to improve products
3. **For Platforms**: Enable intelligent product discovery and comparison

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI Product Review Intelligence System          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │         Reviews CSV (data/reviews.csv)   │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │      ingest_to_endee.py                  │
        │  • Load CSV                              │
        │  • Generate embeddings (sentence-transformers)│
        │  • Store in Endee with metadata          │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │         Endee Vector Database            │
        │  • Stores review embeddings              │
        │  • Metadata: product_id, rating, text   │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │      User Query (Streamlit UI)           │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │      semantic_search.py                  │
        │  • Convert query to embedding            │
        │  • Search Endee (cosine similarity)     │
        │  • Filter by product_id                  │
        │  • Return top-k similar reviews          │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │      rag_engine.py                       │
        │  • Take query + retrieved reviews        │
        │  • Generate prompt with context          │
        │  • Call LLM (OpenAI GPT)                 │
        │  • Extract structured insights           │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │      Insights & Recommendations          │
        │  • Key complaints                        │
        │  • Positive aspects                      │
        │  • Buy/Avoid recommendation              │
        │  • Seller improvement suggestions        │
        │  • Alternative product recommendations   │
        └─────────────────────────────────────────┘
```

---

## 🔍 How It Works

### 1. Semantic Search with Endee

**Endee** is used as the core vector database for storing and searching review embeddings:

- **Storage**: Each review is converted to a 384-dimensional embedding vector using `all-MiniLM-L6-v2` model
- **Indexing**: Vectors are stored in Endee along with metadata (product_id, rating, review_text)
- **Search**: When a user queries, the query is converted to an embedding and Endee performs cosine similarity search
- **Filtering**: Results can be filtered by product_id to focus on specific products
- **Retrieval**: Top-k most similar reviews are returned based on semantic similarity

**Why Endee?**
- Fast vector similarity search
- Efficient storage of embeddings and metadata
- Easy integration with Python
- Scalable for large review datasets

### 2. RAG (Retrieval Augmented Generation)

**RAG** combines retrieval and generation:

1. **Retrieval Phase**: 
   - User query triggers semantic search in Endee
   - Most relevant reviews are retrieved based on semantic similarity

2. **Augmentation Phase**:
   - Retrieved reviews are formatted and included in the LLM prompt
   - This provides context to the LLM about what users actually said

3. **Generation Phase**:
   - LLM (Google Gemini) analyzes the reviews in context
   - Generates structured insights including:
     - Key complaints
     - Positive aspects
     - Summary
     - Buy/Avoid recommendation
     - Seller improvement suggestions
     - Alternative product recommendations

**Benefits of RAG:**
- More accurate insights (grounded in actual reviews)
- Reduces hallucination (LLM uses real data)
- Context-aware responses
- Structured output format

### 3. Recommendation Logic

The recommendation system works at multiple levels:

1. **Buy/Avoid Recommendation**:
   - Analyzes overall sentiment from retrieved reviews
   - Considers rating distribution
   - Identifies critical issues vs. minor complaints
   - Provides clear recommendation with reasoning

2. **Seller Improvement Suggestions**:
   - Extracts common complaints from negative reviews
   - Identifies patterns (e.g., "battery issues", "connectivity problems")
   - Suggests specific, actionable improvements

3. **Alternative Product Recommendations**:
   - Analyzes what users liked in positive reviews
   - Identifies key features that matter to customers
   - Suggests characteristics to look for in alternatives

---

## 🚀 Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip package manager
- (Optional) OpenAI API key for enhanced LLM insights

### Installation

1. **Clone or navigate to the project directory**:
   ```bash
   cd ai-review-intelligence
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   
   **⚠️ Important Note on Dependencies:**
   - Endee requires `numpy>=2.2.4`
   - If you have other packages installed (like tensorflow, mediapipe, numba) that require older numpy versions, you may see dependency conflicts
   - **Solution**: Use a virtual environment (step 2) to isolate this project's dependencies
   - If conflicts persist, you may need to update conflicting packages or use separate environments for different projects

4. **Set up Endee Server (REQUIRED)**:
   - Endee server must be running before using this application
   - **Option 1 - Docker (Recommended):**
     ```bash
     docker run -p 8080:8080 -v endee-data:/data endeeio/endee-server:latest
     ```
   - **Option 2 - Docker Compose:**
     ```bash
     # Create docker-compose.yml (see Endee GitHub)
     docker compose up -d
     ```
   - **Option 3 - Build from Source:**
     ```bash
     git clone https://github.com/EndeeLabs/endee.git
     cd endee
     ./install.sh --release --avx2  # or --neon for Apple Silicon
     NDD_DATA_DIR=./data ./build/ndd-avx2
     ```
   - Verify server is running: `curl http://localhost:8080/api/v1/index/list`
   - For detailed setup, see: [Endee GitHub](https://github.com/EndeeLabs/endee)

5. **Configure OpenAI API** (optional but recommended):
   - Get your API key from [OpenAI](https://platform.openai.com/)
   - You can set it as environment variable:
     ```bash
     export OPENAI_API_KEY="your-api-key-here"
     ```
   - Or enter it in the Streamlit UI sidebar

---

## 📖 Usage

### Step 1: Ingest Reviews to Endee

First, load the reviews into the Endee vector database:

```bash
python ingest_to_endee.py
```

This will:
- Load reviews from `data/reviews.csv`
- Generate embeddings using sentence-transformers
- Store vectors in Endee with metadata

**Expected output:**
```
Loading reviews from data/reviews.csv...
Loaded 115 reviews
Loading embedding model: all-MiniLM-L6-v2...
Generating embeddings...
Generated 115 embeddings of dimension 384
Initializing Endee collection: product_reviews...
Storing vectors in Endee...
Successfully stored 115 vectors in Endee
✅ Ingestion complete!
```

### Step 2: Run the Streamlit App

Launch the web interface:

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

### Step 3: Use the Application

1. **Select a Product**: Choose from the dropdown (PROD001-PROD020)
2. **Enter a Query**: Type your question about the product
3. **Click "Search & Analyze"**: View retrieved reviews and AI insights
4. **Review Results**: 
   - See top-k most similar reviews
   - Read AI-generated insights
   - Get recommendations

---

## 🧪 Example Queries

The system supports various types of queries:

### 1. Issue Identification
```
Query: "What are common issues with this product?"
```
**Returns**: List of common problems, complaints, and technical issues

### 2. Purchase Decision
```
Query: "Is this product worth buying?"
```
**Returns**: Buy/Avoid recommendation with reasoning based on reviews

### 3. Positive Aspects
```
Query: "What do users like most?"
```
**Returns**: Key positive features, strengths, and user satisfaction points

### 4. Improvement Suggestions
```
Query: "What improvements should the seller make?"
```
**Returns**: Specific, actionable suggestions based on negative feedback

### 5. Alternatives
```
Query: "Suggest better alternatives"
```
**Returns**: Characteristics to look for in alternative products

---

## 📂 Project Structure

```
ai-review-intelligence/
│
├── data/
│   └── reviews.csv              # Sample product reviews dataset
│
├── ingest_to_endee.py           # Script to load CSV and store in Endee
├── semantic_search.py           # Semantic search functionality
├── rag_engine.py                # RAG engine for insights generation
├── app.py                       # Streamlit web application
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

### File Descriptions

- **`data/reviews.csv`**: Contains 115+ sample reviews across 20 products (PROD001-PROD020)
- **`ingest_to_endee.py`**: Ingests reviews, generates embeddings, stores in Endee
- **`semantic_search.py`**: Implements semantic search using Endee vector database
- **`rag_engine.py`**: RAG engine that uses LLM to generate insights from retrieved reviews
- **`app.py`**: Streamlit UI for interactive querying and visualization
- **`requirements.txt`**: All required Python packages

---

## 🛠️ Technologies Used

- **Endee**: Vector database for storing and searching embeddings
- **sentence-transformers**: For generating text embeddings (`all-MiniLM-L6-v2`)
- **OpenAI GPT**: LLM for RAG-based insights generation
- **Streamlit**: Web UI framework
- **Pandas**: Data manipulation
- **NumPy**: Numerical operations

---

## 📸 Screenshots

*(Placeholder for application screenshots)*

### Main Interface
- Product selection dropdown
- Query input area
- Retrieved reviews display
- AI insights panel

### Results View
- Color-coded review cards (green for positive, red for negative)
- Similarity scores
- Structured insights output

---

## 🔧 Troubleshooting

### Issue: "Endee collection not found"
**Solution**: Run `ingest_to_endee.py` first to populate the database

### Issue: "OpenAI API error"
**Solution**: 
- Check your API key is correct
- Ensure you have API credits
- The system will use placeholder mode if API is unavailable

### Issue: "No reviews found"
**Solution**: 
- Verify the product_id exists in the dataset
- Try a more general query
- Check that Endee is running

---

## 🎓 Key Concepts Explained

### Vector Embeddings
Text is converted to numerical vectors that capture semantic meaning. Similar texts have similar vectors, enabling semantic search.

### Cosine Similarity
Measures the angle between two vectors. Values range from -1 to 1, where 1 means identical direction (very similar).

### RAG Architecture
Combines the best of both worlds:
- **Retrieval**: Fast, accurate search in vector database
- **Generation**: Natural language understanding from LLMs

---

## 📝 License

This project is provided as-is for educational and demonstration purposes.

---

## 🤝 Contributing

Feel free to extend this project with:
- Additional data sources
- More sophisticated recommendation algorithms
- Multi-product comparison
- Sentiment analysis enhancements
- Real-time review ingestion

---

## 📧 Support

For issues or questions:
1. Check the troubleshooting section
2. Review Endee documentation
3. Verify all dependencies are installed correctly

---

**Built with ❤️ using Endee, RAG, and Semantic Search**
