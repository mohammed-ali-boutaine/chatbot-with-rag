# Chatbot with RAG (Retrieval Augmented Generation)

A powerful, production-ready chatbot application that combines document understanding with intelligent responses using RAG architecture. Upload your documents and chat with them using state-of-the-art AI models.

## Features

### 🎯 Core Capabilities
- **Document Upload & Processing**: Support for PDF, TXT, and MD files
- **Intelligent Text Chunking**: Advanced text splitting with overlap for context preservation
- **Vector Search**: Fast semantic search using Qdrant vector database
- **Multi-LLM Support**: Choose between Google Gemini or local Ollama models
- **Real-time Chat**: Interactive conversational interface with source citations
- **Dockerized Deployment**: Complete containerized setup for easy deployment

### 🤖 AI Models
- **Gemini 2.0 Flash**: Google's latest generative AI (via API)
- **Ollama Integration**: Run models locally (Gemma3, Qwen2.5, etc.)
- **Sentence Transformers**: all-MiniLM-L6-v2 for embeddings (384 dimensions)

### 📊 RAG Pipeline
1. **Document Ingestion**: Upload documents via REST API
2. **Text Chunking**: Split into 800-character chunks with 100-character overlap
3. **Embedding Generation**: Convert chunks to 384-dimensional vectors
4. **Vector Storage**: Store in Qdrant with metadata
5. **Retrieval**: Semantic search for relevant context (top-k)
6. **Generation**: LLM generates answer based on retrieved context


## 📁 Project Structure

```
chatbot-with-rag/
├── backend/
│   ├── main.py                    # FastAPI application entry
│   ├── app.py                     # Legacy ChromaDB code (deprecated)
│   ├── Dockerfile                 # Backend container config
│   ├── requirements.txt           # Python dependencies
│   ├── routes/
│   │   ├── chat.py               # Chat endpoint with RAG logic
│   │   └── upload.py             # Document upload endpoint
│   └── utils/
│       ├── embeddings.py         # Sentence transformer model
│       ├── gemini.py             # Google Gemini integration
│       ├── ollama.py             # Ollama local LLM integration
│       └── qdrant.py             # Qdrant client & connection
├── frontend/
│   ├── src/
│   │   ├── App.jsx               # Main React component
│   │   ├── main.jsx              # React entry point
│   │   └── main.css              # Tailwind styles
│   ├── Dockerfile                # Frontend container config
│   ├── package.json              # Node dependencies
│   └── vite.config.js            # Vite configuration
├── docker-compose.yml            # Multi-container orchestration
├── qdrant_data/                  # Qdrant persistent storage
├── RAG.md                        # RAG documentation
└── README.md                     # This file
```


### 🐳 Running with Docker

**Start all services:**
```bash
docker-compose up --build
```

**Access the application:**
- Frontend: http://localhost:5173
- Backend API: http://localhost:8001
- API Docs: http://localhost:8001/docs
- Qdrant Dashboard: http://localhost:6333/dashboard

**Stop services:**
```bash
docker-compose down
```

### 💻 Local Development

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## 📚 API Endpoints

### Chat Endpoint
```http
POST /chat
Content-Type: application/json

{
  "query": "What is machine learning?",
  "top_k": 3,
  "llm_provider": "ollama",
  "ollama_model": "gemma3:latest"
}
```

**Response:**
```json
{
  "response": "Machine learning is...",
  "sources": [
    {
      "content": "...",
      "metadata": {"filename": "ml.pdf", "chunk_index": 0},
      "score": 0.85
    }
  ]
}
```

### Upload Document
```http
POST /documents/upload
Content-Type: multipart/form-data

file: <pdf/txt/md file>
```

**Response:**
```json
{
  "status": "success",
  "filename": "document.pdf",
  "chunks_created": 45,
  "chunks_stored": 45,
  "processing_time_seconds": 2.34
}
```

### Get Ollama Models
```http
GET /ollama/models
```

## 🎨 Usage

1. **Upload Documents**: Click the upload button and select PDF, TXT, or MD files
2. **Wait for Processing**: Documents are chunked and embedded (progress shown)
3. **Ask Questions**: Type your question in the chat interface
4. **View Sources**: See which document chunks were used for the answer
5. **Switch Models**: Choose between Gemini or Ollama models

## ⚙️ Configuration

### LLM Providers

**Using Ollama (Local):**
- Set `llm_provider: "ollama"` in chat request
- Runs completely offline
- Free to use
- Requires GPU for best performance

**Using Gemini (Cloud):**
- Set `llm_provider: "gemini"` in chat request
- Requires API key
- Faster inference
- Usage-based pricing


---

**Built with ❤️ using FastAPI, React, Qdrant, and AI**
