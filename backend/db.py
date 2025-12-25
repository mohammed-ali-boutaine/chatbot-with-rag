
import chromadb


client = chromadb.HttpClient(host="localhost",port=6333)

collection = client.get_or_create_collection("test")


docs = ["something cool","This is a document about Docker","something else not cool"]
ids = [str(i) for i in range(len(docs))]


collection.add(
    documents=docs,
    ids=ids
    )


results = collection.query(
    query_texts=["How do I use Docker?"],
    n_results=1
)
print(results)