# RAG (Retrieval Augmented Generation) Architecture

## Overview
RAG is a technique that enhances Large Language Models (LLMs) by providing them with relevant context from external knowledge sources. This allows the model to generate more accurate, up-to-date, and contextually relevant responses.

## The 5-Step RAG Pipeline

### 1. Load & Split (The "Chopping" Phase)
Documents need to be broken down into manageable pieces before processing.

**Steps:**
- **Load**: Extract text from various sources (PDFs, Markdown, databases, web pages)
- **Chunk**: Break text into smaller pieces (typically 500–1,000 characters)
- **Overlap**: Maintain context by including a small portion of the previous chunk in the next one (prevents losing context mid-sentence)

**Why it matters**: Large documents can't be processed all at once due to token limits and relevance requirements.

---

### 2. Embed (The "Translation" Phase)
Transform text into numerical representations that computers can understand and compare.

**How it works:**
- Use an **Embedding Model** to convert text chunks into vectors (arrays of numbers)
- Similar meanings produce vectors that are mathematically close to each other

**Popular Embedding Models:**
- OpenAI's `text-embedding-3-small`
- HuggingFace's `all-MiniLM-L6-v2`
- Cohere's Embed models
- Google's text-embedding models

**Key concept**: Semantic similarity is captured through vector proximity in high-dimensional space.

---

### 3. Store (The "Library" Phase)
Vectors are stored in specialized databases optimized for similarity search.

**Vector Database Options:**
- **ChromaDB** - Open-source, easy to use, great for development
- **Pinecone** - Managed service, scalable
- **Weaviate** - Open-source with rich features
- **FAISS** - Facebook's library, highly performant
- **Qdrant** - Rust-based, high performance
- **Milvus** - Enterprise-ready, distributed

**Benefits**: Lightning-fast semantic searches across millions of documents.

---

### 4. Retrieve (The "Search" Phase)
When a user asks a question, find the most relevant context.

**Process:**
1. Convert the user's question into a vector using the same embedding model
2. Search the vector database for the top K most similar chunks (typically 3–5)
3. Rank results by similarity score
4. Return the most relevant text chunks

**Optimization techniques:**
- Hybrid search (combining vector + keyword search)
- Metadata filtering
- Re-ranking with cross-encoders

---

### 5. Generate (The "Answering" Phase)
Use the retrieved context to generate an accurate response.

**Prompt Structure:**
```
Context: [Retrieved Chunks]

Question: [User Query]

Instructions: Using only the information provided in the context above, 
please answer the following question. If the answer cannot be found 
in the context, say "I don't have enough information to answer that."

Answer:
```

**LLM Options:**
- GPT-4o / GPT-4 (OpenAI)
- Claude 3.5 Sonnet (Anthropic)
- Gemini Pro (Google)
- Llama 3 (Meta)

---

## ChromaDB Implementation

### What is ChromaDB?
ChromaDB is an open-source embedding database designed for AI applications. It's easy to use, lightweight, and perfect for RAG systems.

### Running ChromaDB with Docker

**Client-Server Mode**: Run ChromaDB as a standalone container that your application connects to via HTTP.

**Docker Setup:**
```yaml
services:
  chromadb:
    image: chromadb/chroma:latest
    container_name: chatbot_chromadb
    ports:
      - "6333:8000"
    volumes:
      - ./chromadb:/chroma/chroma
    environment:
      IS_PERSISTENT: "TRUE"
      ANONYMIZED_TELEMETRY: "FALSE"
```

### ChromaDB Features
- **Persistent Storage**: Data survives container restarts
- **Metadata Filtering**: Filter by document properties
- **Multiple Collections**: Organize embeddings by topic/source
- **Built-in Embedding**: Can use default embedding function or custom models

---

## Best Practices

### Data Preparation
- Clean and normalize text before chunking
- Choose appropriate chunk sizes based on your use case
- Use meaningful metadata for filtering

### Embedding Strategy
- Use the same embedding model for indexing and querying
- Consider domain-specific models for specialized content
- Monitor embedding costs and performance

### Retrieval Optimization
- Experiment with different K values (number of retrieved chunks)
- Implement hybrid search for better accuracy
- Use metadata filters to narrow results

### Generation Quality
- Craft clear system prompts
- Include instructions to cite sources
- Implement fallback responses for low-confidence answers
- Add source attribution in responses

---

## Common Use Cases

1. **Customer Support**: Query knowledge base for support articles
2. **Documentation Q&A**: Answer questions about product docs
3. **Research Assistant**: Find relevant papers and information
4. **Legal/Compliance**: Search through regulations and policies
5. **Internal Knowledge**: Company wikis and documentation

---

## Performance Considerations

- **Indexing Time**: Depends on document volume and embedding model
- **Query Latency**: Vector databases are typically <100ms for searches
- **Scalability**: Choose distributed solutions for large-scale deployments
- **Cost**: Consider embedding API costs vs. self-hosted models
