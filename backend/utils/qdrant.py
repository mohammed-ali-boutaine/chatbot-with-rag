import os
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import time

QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))
COLLECTION_NAME = "ai_database"

_client = None

def get_client():
    global _client
    if _client is None:
        max_retries = 15
        retry_delay = 3
        
        for attempt in range(max_retries):
            try:
                _client = QdrantClient(
                    host=QDRANT_HOST,
                    port=QDRANT_PORT,
                    timeout=5.0
                )
                
                # verify connection 
                _client.get_collections()
                print(f"connected to Qdrant at {QDRANT_HOST}:{QDRANT_PORT}")
                
                _ensure_collection_exists()
                break
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"⏳ Attempt {attempt + 1}/{max_retries}: Waiting for Qdrant... ({str(e)[:100]})")
                    time.sleep(retry_delay)
                else:
                    print(f"Failed to connect to Qdrant after {max_retries} attempts")
                    raise ConnectionError(f"Could not connect to Qdrant at {QDRANT_HOST}:{QDRANT_PORT} after {max_retries} attempts. Last error: {e}")
    return _client

def _ensure_collection_exists():
    global _client
    try:
        collections = _client.get_collections().collections
        collection_names = [col.name for col in collections]
        
        if COLLECTION_NAME not in collection_names:
            _client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE)
            )
            print(f"Created collection '{COLLECTION_NAME}'")
        else:
            print(f"Collection '{COLLECTION_NAME}' already exists")
    except Exception as e:
        print(f"Warning: Could not verify/create collection: {e}")

def get_collection_name():
    """Returns the collection name being used"""
    return COLLECTION_NAME
