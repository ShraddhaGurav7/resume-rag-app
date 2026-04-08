from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline, GenerationConfig
from langchain_huggingface import HuggingFacePipeline
import torch


# ----------------------------
# LOAD PHI-2 MODEL
# ----------------------------
model_name = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

tokenizer = AutoTokenizer.from_pretrained(model_name)

model = AutoModelForCausalLM.from_pretrained(
    model_name,
    dtype=torch.float32,
    device_map="auto"
)

pipe = pipeline(
    "text-generation",
    model=model,
    tokenizer=tokenizer
)

llm = HuggingFacePipeline(pipeline=pipe)


# ----------------------------
# TEXT CLEANING
# ----------------------------
def clean_text(text):
    return text.replace("\n", " ").strip()


# ----------------------------
# PROCESS RESUME (RAG)
# ----------------------------
def process_resume(file_path):
    loader = PyPDFLoader(file_path)
    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-mpnet-base-v2"
    )

    db = FAISS.from_documents(chunks, embeddings)

    return db


# ----------------------------
# ASK QUESTION
# ----------------------------
def ask_question(db, query):
    docs = db.similarity_search(query, k=2)

    context = "\n".join([clean_text(doc.page_content) for doc in docs])

    prompt = f"""
    You are a career advisor.

    Analyze the resume and suggest suitable job roles.

    Resume:
    {context[:700]}

    Question: {query}

    Rules:
    - Only suggest job roles (NOT steps or instructions)
    - Only roles relevant to data science / analytics
    - Keep answer short (3-5 roles)
    - No explanations

    Answer format:
    - Role 1
    - Role 2
    - Role 3
    """

    output = pipe(
        prompt,
        max_new_tokens=80,
        temperature=0.3,
        do_sample=True,
        pad_token_id=tokenizer.eos_token_id
    )[0]["generated_text"]

    # ✅ Extract only answer
    if "Answer:" in output:
        answer = output.replace(prompt, "").strip()
    else:
        answer = output.replace(prompt, "").strip()

    return answer