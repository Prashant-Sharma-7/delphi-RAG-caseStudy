from app.models.llm import generate_response


def handle_general_query(query: str):

    prompt = f"""You are Delphi, a helpful AI research assistant.
    Answer the user's question clearly, concisely, and helpfully.

    User Question: {query}

    Answer:
    """
    
    answer = generate_response(prompt)
    return {
        "query": query,
        "final_answer": answer
    }