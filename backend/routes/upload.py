from fastapi import UploadFile, File, HTTPException, APIRouter
from pypdf import PdfReader

from utils.embeddings import model
from utils.qdrant import get_client, get_collection_name
from qdrant_client.models import PointStruct


from langchain_text_splitters import RecursiveCharacterTextSplitter
from datetime import datetime
import uuid

router = APIRouter()

# splitter
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100
)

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
        try:

            reader = PdfReader(file.file)
            text = "".join(page.extract_text() or "" for page in reader.pages)
        except Exception as e:
            raise HTTPException(status_code=422, detail=f"Failed to process PDF: {str(e)}")


    if not text.strip():
        raise HTTPException(status_code=400, detail="Empty document")

    # chunk
    chunks = text_splitter.split_text(text)

    # embeddings
    embeddings = model.encode(chunks, convert_to_numpy=True)

    # store in qdrant db
    qdrant_client = get_client()
    collection_name = get_collection_name()

    total_added = 0

    for i in range(0, len(chunks), BATCH_SIZE):
        batch_chunks = chunks[i:i+BATCH_SIZE]
        batch_embeddings = embeddings[i:i+BATCH_SIZE]

        ids = [i + j for j in range(len(batch_chunks))]

        points = [
            PointStruct(
                id=int(str(uuid.uuid4().int)[:18]),  # Use first 18 digits of UUID as integer ID
                vector=embedding.tolist(),
                payload={
                    "document": chunk,
                    "metadata": {
                        "filename": file.filename,
                        "chunk_index": idx,
                        "file_type": filename.split(".")[-1]
                    }
                }
            )
            for idx, (chunk, embedding) in enumerate(zip(batch_chunks, batch_embeddings))
        ]

        qdrant_client.upsert(
            collection_name=collection_name,
            points=points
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
