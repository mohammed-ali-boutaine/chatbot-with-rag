import os
import requests
import json

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "localhost")
OLLAMA_PORT = os.getenv("OLLAMA_PORT", "11434")

if OLLAMA_HOST.startswith("http://") or OLLAMA_HOST.startswith("https://"):
    OLLAMA_BASE_URL = f"{OLLAMA_HOST}:{OLLAMA_PORT}" if ":" not in OLLAMA_HOST.replace("http://", "").replace("https://", "") else OLLAMA_HOST
else:
    OLLAMA_BASE_URL = f"http://{OLLAMA_HOST}:{OLLAMA_PORT}"

DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:latest")



def generate(prompt: str, model: str = None, stream: bool = False) -> str:

    if model is None:
        model = DEFAULT_MODEL
        
    url = f"{OLLAMA_BASE_URL}/api/generate"
    
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": stream
    }
    
    try:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        
        if stream:
            return response.text
        else:
            result = response.json()
            return result.get("response", "")
            
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to generate response from Ollama: {str(e)}")


def chat(messages: list, model: str = None, stream: bool = False) -> str:
  
    if model is None:
        model = DEFAULT_MODEL
        
    url = f"{OLLAMA_BASE_URL}/api/chat"
    
    payload = {
        "model": model,
        "messages": messages,
        "stream": stream
    }
    
    try:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        
        if stream:
            return response.text
        else:
            result = response.json()
            message = result.get("message", {})
            return message.get("content", "")
            
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to chat with Ollama: {str(e)}")


def list_models() -> list:
    url = f"{OLLAMA_BASE_URL}/api/tags"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        result = response.json()
        return result.get("models", [])
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to list Ollama models: {str(e)}")


def check_connection() -> bool:
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        return response.status_code == 200
    except:
        return False
