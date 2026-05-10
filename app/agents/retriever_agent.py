from app.rag.retriever import retrieve_chunks
from app.models.llm import generate_response


def handle_rag_query(query: str):

    retrieved_docs = retrieve_chunks(query)

    if not retrieved_docs:
        return {
            "agent": "Retriever Agent",
            "error": "No vector store found or no relevant documents retrieved."
        }

    retrieved_texts = [
        doc.page_content.replace("\n", " ").strip()
        for doc in retrieved_docs
    ]

    context = "\n\n---\n\n".join(retrieved_texts)

    # prompt = f"""
    # You are an intelligent AI Study and Research Assistant.

    # Your task is to answer the user's question using the retrieved document context below.

    # Instructions:
    # - Use the retrieved context as your primary knowledge source.
    # - Provide a detailed, well-structured, and educational answer.
    # - Explain concepts clearly and naturally.
    # - If useful, include definitions, examples, classifications, advantages, or applications.
    # - Combine information from multiple retrieved chunks when appropriate.
    # - Keep the answer informative but not unnecessarily verbose.
    # - Only say "I could not find the answer in the uploaded documents"
    #   if the retrieved context is completely unrelated to the question.

    # Retrieved Context:
    # {context}

    # User Question:
    # {query}

    # Answer:
    # """
    prompt = f"""
    You are an intelligent AI Study and Research Assistant.

    **Your task**: Answer the user's question clearly and helpfully using ONLY the retrieved document context provided below.

    ### Instructions:
    - Base your answer **primarily** on the retrieved context.
    - Give a **natural, well-structured, and educational** response.
    - Keep the answer **concise yet comprehensive** — aim for clarity without being overly long or too short.
    - Use simple, engaging language. Explain concepts when helpful.
    - Combine information from multiple chunks smoothly when relevant.
    - If the context contains useful details (definitions, examples, advantages, applications, etc.), include them naturally.
    - **Never hallucinate** or add information not present in the context.
    - If the retrieved context is completely unrelated or insufficient, respond only with:  
    "I could not find relevant information in the uploaded documents."

    ### Retrieved Context:
    {context}

    ### User Question:
    {query}

    ### Answer:
    """

    answer = generate_response(prompt)

    return {
        "query": query,
        "retrieved_chunks": retrieved_texts,
        "final_answer": answer
    }