from fastapi import FastAPI
from app.models.llm import generate_response
from app.agents.coordinator import classify_query
from app.agents.coordinator import rewrite_query
from app.agents.tool_agent import handle_tool_query
from app.rag.ingest import process_pdf
from app.rag.retriever import retrieve_chunks
from app.agents.retriever_agent import handle_rag_query
from app.agents.coordinator import route_query
from fastapi import UploadFile, File
import shutil
from pydantic import BaseModel
import os
import duckdb





from app.config import (
    UPLOAD_DIR,
    FAISS_PATH,
    DB_PATH
)

app = FastAPI()

class QueryRequest(BaseModel):
    query: str
    history: str = ""


@app.get("/")
def home():

    return {
        "message": "Delphi Multi-Agent Research Assistant Running"
    }


@app.get("/test-llm")
def test_llm():

    response = generate_response(
        "Explain what Retrieval-Augmented Generation is in 3 lines."
    )

    return {
        "response": response
    }


@app.post("/upload")
def upload_pdf(file: UploadFile = File(...)):

    file_path = f"{UPLOAD_DIR}/{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    ingestion_result = process_pdf(file_path)

    return {
        "filename": file.filename,
        "status": "uploaded and processed",
        "ingestion_result": ingestion_result
    }

@app.get("/classify")
def classify(query: str):

    category = classify_query(query)

    return {
        "query": query,
        "category": category
    }

@app.get("/tool")
def tool(query: str):

    response = handle_tool_query(query)

    return response

@app.get("/retrieve")
def retrieve(query: str):

    docs = retrieve_chunks(query)

    return {
        "query": query,
        "retrieved_chunks": [
            doc.page_content
            for doc in docs
        ]
    }

@app.get("/rag")
def rag(query: str):

    response = handle_rag_query(query)

    return response

@app.post("/ask")
async def ask_question(request: QueryRequest):

    standalone_query = rewrite_query(request.query, request.history)

    response = route_query(standalone_query)

    return response

@app.get("/documents")
def get_documents():

    if not os.path.exists(UPLOAD_DIR):
        return {"documents": []}

    documents = os.listdir(UPLOAD_DIR)

    return {
        "documents": documents
    }

@app.delete("/reset")
def reset_knowledge_base():

    # Delete uploaded files
    if os.path.exists(UPLOAD_DIR):
        shutil.rmtree(UPLOAD_DIR)

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Delete FAISS index
    if os.path.exists(FAISS_PATH):
        shutil.rmtree(FAISS_PATH)

    # Clear DuckDB table
    conn = duckdb.connect(DB_PATH)

    conn.execute("DROP TABLE IF EXISTS chunks")

    conn.close()

    return {
        "message": "Knowledge base reset successful"
    }