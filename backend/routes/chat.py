

from fastapi import APIRouter


router = APIRouter()

@router.post("/chat")
def chat():
    # Receive user question
    # Embed the question
    # Retrieve top-k chunks
    # Build prompt with context
    # Call LLM
    # Return answer
    pass




#######################

import chromadb
import google.generativeai as genai
from google.genai import types

import os
from dotenv import load_dotenv

load_dotenv()


api_key = os.getenv("GEMINI_API_KEY")

# client = genai.Client(api_key=api_key)
client = genai.GenerativeModel("gemini-2.5-flash")


response = client.generate_content(
    # model="gemini-2.5-flash",
    contents="Explain how AI works in simple way",
    stream=True,
    # config=types.GenerateContentConfig(
    #     temperature=1.5
    # ),
    
)

for chunk in response:
    if chunk.text:
        print(chunk.text, end="", flush=True)

print(response)


# client = chromadb.HttpClient(host="localhost",port=6333)
# collection = client.get_or_create_collection("ai_database")



# results = collection.query(
#     query_texts=["what is machinel learning"],
#     n_results=5,

#     include=["documents","distances"]
# )

# import pprint
# pprint.pprint(results)




#######################



import chromadb


client = chromadb.HttpClient(host="localhost",port=6333)
collection = client.get_or_create_collection("ai_database")



# get resources
# extract pds (read text)
# normalize data
# split into chenks




# docs = ["something cool","This is a document about Docker","something else not cool"]
# ids = [str(i) for i in range(len(docs))]


# collection.add(
#     documents=docs,
#     ids=ids
#     )


results = collection.query(
    query_texts=["what is machinel learning"],
    n_results=5,

    include=["documents","distances"]
)

import pprint
pprint.pprint(results)