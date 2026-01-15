from fastapi import APIRouter,HTTPException
from pydantic import BaseModel ,Field
from typing import Optional, Literal
# from qdrant_client.models import Filter, FieldCondition, MatchValue
# import os

from utils.embeddings import model
from utils.gemini import client
from utils.qdrant import get_client, get_collection_name
from utils import ollama



class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    top_k: Optional[int] = Field(default=3, ge=1, le=10)
    llm_provider: Optional[Literal["gemini", "ollama"]] = Field(default="ollama")
    ollama_model: Optional[str] = Field(default="gemma3:latest")

class ChatResponse(BaseModel):
    response: str
    sources: Optional[list] = None 


router = APIRouter()

@router.get("/ollama/models")
def get_ollama_models():
    """Get list of available Ollama models"""
    try:
        models = ollama.list_models()
        return {
            "status": "success",
            "models": models,
            "ollama_connected": True
        }
    except Exception as e:
        return {
            "status": "error",
            "models": [],
            "ollama_connected": False,
            "error": str(e)
        }

@router.post("/chat")
def chat(request:ChatRequest)->ChatResponse:

    #  embed user question 
    query = request.query
    # return numpy array but qdrant expect list
    embedded_question = model.encode(query).tolist()

    # retrieve top-k chunks
    qdrant_client = get_client()
    results = qdrant_client.query_points(
        collection_name=get_collection_name(),
        query=embedded_question,
        limit=request.top_k,
        with_payload=True,
        with_vectors=False
    ).points

    # format results
    sources = []
    if results:
        for i, point in enumerate(results):
            source = {
                "content": point.payload.get("document", ""),
                "metadata": point.payload.get("metadata", {}),
                "score": point.score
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

    try:
        # Choose LLM provider : ollama or gemini
        if request.llm_provider == "ollama":
            response_text = ollama.generate(prompt, model=request.ollama_model)
        else:
            response = client.generate_content(prompt)
            response_text = response.text
        
        return ChatResponse(
            response=response_text,
            sources=sources
            )

    except Exception as e:
        print("error",e)
        raise HTTPException(
        status_code=500, 
        detail=f"Failed to generate response: {str(e)}"
    )

