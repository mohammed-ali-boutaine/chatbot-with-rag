from fastapi import UploadFile, File, HTTPException, APIRouter, status
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from datetime import datetime
import chromadb
import uuid

router = APIRouter()

# splitter
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100
)

# embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# chroma client
client = chromadb.HttpClient(host="chromadb", port=6333)

BATCH_SIZE = 50

@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):

    start_time = datetime.now()

    filename = file.filename.lower()

    if not filename.endswith((".pdf", ".txt", ".md")):
        raise HTTPException(status_code=400, detail="Unsupported file type")

    # read file
    if filename.endswith((".txt", ".md")):
        content = await file.read()
        text = content.decode("utf-8")

    else:
        reader = PdfReader(file.file)
        text = "".join(page.extract_text() or "" for page in reader.pages)

    if not text.strip():
        raise HTTPException(status_code=400, detail="Empty document")

    # chunk
    chunks = text_splitter.split_text(text)

    # embeddings
    embeddings = model.encode(chunks, convert_to_numpy=True)

    # store in chroma db
    collection = client.get_or_create_collection("ai_database")

    total_added = 0

    for i in range(0, len(chunks), BATCH_SIZE):
        batch_chunks = chunks[i:i+BATCH_SIZE]
        batch_embeddings = embeddings[i:i+BATCH_SIZE]

        ids = [str(uuid.uuid4()) for _ in batch_chunks]

        metadatas = [
            {
                "filename": file.filename,
                "chunk_index": i + idx,
                "file_type": filename.split(".")[-1]
            }
            for idx in range(len(batch_chunks))
        ]

        collection.add(
            ids=ids,
            documents=batch_chunks,
            embeddings=batch_embeddings.tolist(),
            metadatas=metadatas
        )

        total_added += len(batch_chunks)

    return {
        "status": "success",
        "filename": file.filename,
        "chunks_created": len(chunks),
        "chunks_stored": total_added,
        "processing_time_seconds": round(
            (datetime.now() - start_time).total_seconds(), 2
        )
    }
