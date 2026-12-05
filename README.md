# ComplyBot — AI-Powered Company Policy Compliance Assistant

A Retrieval-Augmented Generation (RAG) compliance assistant that lets employees upload company policy PDFs, ask natural-language policy questions, and verify whether proposed actions are **COMPLIANT**, **NON-COMPLIANT**, or **REQUIRES APPROVAL** — backed by exact document, section, and page references.

## Architecture

- **Backend:** FastAPI (`backend/app/`)
  - **Ingestion:** PyMuPDF (`fitz`) structure-aware PDF parser + section/clause-aware semantic chunker
  - **Retrieval:** `sentence-transformers` embeddings + persistent ChromaDB (`data/vectordb/`) + Cross-Encoder reranking
  - **Compliance Engine:** Pluggable LLM client (`gemini`, `openai`, or local `ollama`) + evidence/conflict validator
- **Frontend:** React + TypeScript + Vite + Tailwind CSS (`frontend/`)

## Quick Start

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
copy .env.example .env
```

Edit `backend/.env` and set your `LLM_PROVIDER` (`gemini`, `openai`, or `ollama`) and corresponding API key.

Start the API server:

```bash
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

## Running Tests

```bash
pytest tests/
```
