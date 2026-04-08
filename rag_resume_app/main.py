from fastapi import FastAPI, UploadFile, File
from rag_pipeline import process_resume, ask_question
import shutil

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# ✅ CORS FIX (Frontend ready)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db = None


@app.get("/")
def home():
    return {"message": "RAG Resume Assistant Running"}


@app.post("/upload")
async def upload_resume(file: UploadFile = File(...)):
    global db

    file_path = f"temp_{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    db = process_resume(file_path)

    return {"message": "Resume uploaded and processed successfully"}


@app.post("/ask")
def ask(query: str):
    global db

    if db is None:
        return {"error": "Upload resume first"}

    answer = ask_question(db, query)

    return {"answer": answer}