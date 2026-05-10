import os
import duckdb
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

from app.config import (
    DB_PATH,
    FAISS_PATH,
)

# FAISS_PATH = "faiss_index"
# DB_PATH = "data/rag_metadata.db"



embedding_function = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


def store_metadata(chunks):

    conn = duckdb.connect(DB_PATH)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id BIGINT,
            content TEXT,
            source TEXT,
            page INTEGER
        )
    """)

    # Remove existing rows
    if chunks:
        source = chunks[0].metadata.get("source", "unknown")
        conn.execute("DELETE FROM chunks WHERE source = ?", (source,))


    for i, chunk in enumerate(chunks):

        source = chunk.metadata.get("source", "unknown")
        page = chunk.metadata.get("page", 0)

        conn.execute("""
            INSERT INTO chunks VALUES (?, ?, ?, ?)
        """, (
            i,
            chunk.page_content,
            source,
            page
        ))

    conn.close()


def create_and_save_vector_store(chunks):

    new_vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embedding_function
    )

    faiss_index_file = os.path.join(
        FAISS_PATH,
        "index.faiss"
    )

    # If existing vector store exists, merge it
    if os.path.exists(faiss_index_file):

        existing_vector_store = FAISS.load_local(
            FAISS_PATH,
            embedding_function,
            allow_dangerous_deserialization=True
        )

        existing_vector_store.merge_from(new_vector_store)

        existing_vector_store.save_local(FAISS_PATH)

    else:

        new_vector_store.save_local(FAISS_PATH)

    store_metadata(chunks)

    return True

def load_vector_store():

    if not os.path.exists(FAISS_PATH):

        return None

    vector_store = FAISS.load_local(
        FAISS_PATH,
        embedding_function,
        allow_dangerous_deserialization=True
    )

    return vector_store