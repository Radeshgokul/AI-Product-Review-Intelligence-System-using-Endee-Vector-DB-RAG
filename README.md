# 🔍 PRISM-AI: Product Review Intelligence System

A high-performance AI application leveraging **Endee Vector Database**, **Google Gemini**, and **Semantic Search** to provide intelligent insights and recommendations from product reviews.

## 🚀 Key Features

- **Semantic Search**: Find reviews based on concept and intent using vector embeddings, not just keywords.
- **RAG Architecture**: Retrieval-Augmented Generation using Endee to ground AI responses in factual customer feedback.
- **Actionable Insights**: Automatically identifies key complaints, positive aspects, and buy/avoid recommendations.
- **High-Performance Vector DB**: Powered by **Endee**, a local-first, SIMD-optimized vector database.
- **Interactive Dashboard**: A clean, responsive Streamlit interface for analysis.

---

## 🏗️ System Architecture

1.  **Vector Database (Endee)**: Stores embeddings and performs ultra-fast similarity searches.
2.  **Embedding Engine**: Uses `all-MiniLM-L6-v2` to convert text into 384-dimensional vectors.
3.  **Intelligence Layer (Gemini)**: Analyzes retrieved reviews to generate structured summaries and advice.
4.  **UI (Streamlit)**: Provides a user-friendly interface for browsing 20 unique products and 115+ reviews.

---

## 🛠️ Setup Instructions

### 1. Prerequisites
- Docker & Docker Compose
- Python 3.9+
- [Google Gemini API Key](https://aistudio.google.com/)

### 2. Environment Configuration
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY="your_google_ai_key"
NDD_AUTH_TOKEN="prism_secret_token"
```

### 3. Start Endee Vector Database
```bash
docker-compose up -d
```
This launches the Endee server at `http://localhost:8080`.

### 4. Application Setup
```bash
# Install dependencies
pip install -r requirements.txt
pip install -r ai-review-intelligence/requirements.txt

# Ingest data into Endee
python ai-review-intelligence/ingest_to_endee.py

# Run the dashboard
streamlit run ai-review-intelligence/app.py
```

---

## 📊 Dataset Status
The system currently includes a diverse dataset:
- **Unique Products**: 20 (including Sony WH-1000XM5, PlayStation 5, Kindle Paperwhite, etc.)
- **Total Reviews**: 115+
- **Embedding Dimensions**: 384

---

## 📡 Endee Integration
PRISM-AI uses the official Endee client to manage vector indices:
- **Indexing**: Managed via `upsert()` for updates and insertions.
- **Retrieval**: Uses `query()` with cosine similarity for high-precision semantic matching.

---

**Built with ❤️ using Endee, RAG, and Streamlit**

## 📄 License

MIT © EndeeLabs & Contributors
