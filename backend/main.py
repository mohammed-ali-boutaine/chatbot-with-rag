from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware 
from routes.chat import router as chatRouter
from routes.upload import router as chatUpload
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(chatRouter)
app.include_router(chatUpload)

@app.get("/")
def root():
    return {"message": "FastAPI is running"}
