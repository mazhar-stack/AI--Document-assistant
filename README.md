# 📄 AI-Powered Document RAG Assistant

A Retrieval-Augmented Generation (RAG) system that allows users to upload documents and chat with them using high-speed inference.

## 🛠️ Tech Stack
- **LLM:** Groq (Llama-3.3-70B)
- **Vector DB:** MongoDB Atlas (Vector Search)
- **Embeddings:** HuggingFace `all-MiniLM-L6-v2` (Local)
- **Backend:** FastAPI
- **Frontend:** Streamlit

## 🚀 Getting Started
1. Clone the repo.
2. Install dependencies: `pip install -r requirements.txt`
3. Set up your `.env` with `GROQ_API_KEY` and `MONGODB_URI`.
4. Run Backend: `uvicorn app.main:app --reload`
5. Run Frontend: `streamlit run app/frontend.py`
