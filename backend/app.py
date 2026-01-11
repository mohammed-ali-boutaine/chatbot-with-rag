
import os 
import re
import time
import chromadb


from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer


# embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# chroma db connection
client = chromadb.HttpClient(host="localhost",port=6333)


def extract_pdf(path : str) :

    reader = PdfReader(path)
    pdf_pages = []

    for i,page in enumerate(reader.pages):

        text = page.extract_text()

        if text:
            pdf_pages.append({
                "page":i+1,
                 "text":text
            })
    
    return pdf_pages


def normalize_text(text):
    text = re.sub(r'\s+', ' ', text) 
    text = re.sub(r'page \d+', '', text, flags=re.IGNORECASE) 
    return text.strip()


text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100,
    separators=["\n\n", "\n", ".", " ", ""]
)


# use dir root + resources 
folder_name= "./resources"
folder = os.listdir(folder_name)

print(folder)
all_chunks = []

for file in folder:


    if not file.endswith(".pdf"):
        continue



    print("File:" , file)
    start = time.perf_counter()


    pdf_path = os.path.join(folder_name,file)

    # extract pdf pages 
    pdf_pages = extract_pdf(pdf_path)


    # 

    for page in pdf_pages:

        clean_text = normalize_text(page["text"])

        chunks = text_splitter.split_text(clean_text)

        for idx, chunk in enumerate(chunks):

            all_chunks.append({
                "content": chunk,
                "metadata": {
                    "source": file,
                    "page": page["page"],
                    "chunk": idx
                }
            })


    end = time.perf_counter()

    print(f"Time taken: {end - start:.2f} seconds")
    print(f"--"*20)

print("finished")
print(all_chunks[:2])




# embedding with sentence transformer , minilm
texts = [chunk["content"] for chunk in all_chunks]


embeddings = model.encode(
    texts,
    show_progress_bar=True,
    convert_to_numpy=True
)

embedded_chunks = []
for chunk, emb in zip(all_chunks, embeddings):
    embedded_chunks.append({
        "content": chunk["content"],
        "embedding": emb.tolist(),
        "metadata": chunk["metadata"]
    })

print(f"Embedded {len(embedded_chunks)} chunks")



collection = client.get_or_create_collection("ai_database")

# insert embedding + handle max batch size
batch_size = 5000
for batch_start in range(0, len(embedded_chunks), batch_size):
    batch_end = min(batch_start + batch_size, len(embedded_chunks))
    batch = embedded_chunks[batch_start:batch_end]
    
    collection.add(
        ids=[str(i) for i in range(batch_start, batch_end)],
        embeddings=[chunk["embedding"] for chunk in batch],
        documents=[chunk["content"] for chunk in batch],
        metadatas=[chunk["metadata"] for chunk in batch]
    )
    
    print(f"Added batch {batch_start}-{batch_end} ({len(batch)} chunks)")

print(f"Total: Added {len(embedded_chunks)} chunks to collection")



# use a model
# embed user query 
# retieve relevant chunks 
# build a prompt
# generate response (send promt to llm with chunks)