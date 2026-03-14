# LegalGist — AI-Powered Legal Document Analyser

RAG-based Q&A system for legal documents using FAISS, Gemini LLM, Tesseract-OCR, and Flask.

## Features
- Upload any legal PDF (250+ pages supported)
- 95%+ OCR accuracy via Tesseract + OpenCV preprocessing
- Context-aware Q&A using FAISS vector search + Gemini LLM
- Sub-2-second response times
- Chunked ingestion with overlap strategy for cross-page context

## API Endpoints

### `GET /`
Health check

### `POST /upload`
Upload a legal PDF document
- Form field: `file` (PDF)

### `POST /ask`
Ask a question about the uploaded document
```json
{
  "doc_id": "contract.pdf",
  "question": "What is the termination clause?"
}
```

## Setup

```bash
# Clone repo
git clone https://github.com/wuvoppai/LegalGist.git
cd LegalGist

# Add your API key
echo "GEMINI_API_KEY=your_key_here" > .env

# Run with Docker
docker build -t legalgist .
docker run -d -p 5000:5000 --env-file .env legalgist
```

## Stack
Python, Flask, RAG, FAISS, Gemini API, Tesseract-OCR, OpenCV, PyMuPDF, Docker, AWS EC2
