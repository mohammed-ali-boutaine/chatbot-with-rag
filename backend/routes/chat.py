from fastapi import APIRouter,HTTPException
from pydantic import BaseModel ,Field
from typing import Optional

from utils.embeddings import model
from utils.gemini import client
from utils.chroma import collection as chromadb_collection



class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    top_k: Optional[int] = Field(default=3, ge=1, le=10)

class ChatResponse(BaseModel):
    response: str
    sources: Optional[list] = None 


router = APIRouter()

@router.post("/chat")
def chat(request:ChatRequest)->ChatResponse:

    #  embed user question 
    query = request.query
    embedded_question = model.encode(query).tolist()

    # retrieve top-k chunks
    results = chromadb_collection.query(
        query_embeddings=[embedded_question],
        n_results=request.top_k,
        include=["documents","distances","metadatas"]
    )

    # format results
    sources = []
    if results['documents'] and results['documents'][0]:
        for i, doc in enumerate(results['documents'][0]):
            source = {
                "content": doc,
                "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                "distance": results['distances'][0][i] if results['distances'] else None
            }
            sources.append(source)

    context = "\n\n".join([
        f"Document {i+1}: {doc['content']}" 
        for i, doc in enumerate(sources)
    ])

    # build prompt with context

    prompt = f"""
    Based on the following context documents, please answer the question.
    If the answer cannot be found in the context, say so.

    Context:
    {context}

    Question: {query}

    Answer:
    """

    # Call LLM
    try:
        response = client.generate_content(prompt)
        # return answer

        return ChatResponse(
            response=response.text,
            sources=sources
            )

    except Exception as e:
        print("error",e)
        raise HTTPException(
        status_code=500, 
        detail=f"Failed to generate response: {str(e)}"
    )

