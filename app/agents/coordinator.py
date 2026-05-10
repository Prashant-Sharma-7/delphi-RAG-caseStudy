from app.models.llm import generate_response
from app.agents.general_agent import handle_general_query
from app.agents.retriever_agent import handle_rag_query
from app.agents.tool_agent import handle_tool_query
from app.rag.retriever import retrieve_with_scores

from app.config import (
    SIMILARITY_THRESHOLD,
)

def rewrite_query(current_query: str, chat_history: str):
    if not chat_history:
        return current_query
        
    prompt = f"""
    Given the following conversation history, rewrite the user's latest query so that it is a standalone question. 
    Resolve any pronouns (like "it", "that", "they") to their specific subjects.
    If the query is already standalone, return it exactly as is.
    Output ONLY the rewritten query.
    
    History: {chat_history}
    Latest Query: {current_query}
    """
    return generate_response(prompt).strip()

def classify_query(query: str):

    prompt = f"""
    You are a strict routing agent. Your ONLY job is to classify the user's query into one of three categories. 
    Do not answer the query. Output ONLY the category name.

    Categories:
    1. RAG: The user is asking about specific information that would be found in our uploaded documents (e.g., "What does the document say about X?", "Summarize the PDF", "What are the rules for Y?").
    2. TOOL:
    The user is asking for:
    - mathematical calculations
    - arithmetic
    - current information
    - latest news
    - weather
    - live information
    - web search related queries

    Examples:
    - "What is 25 * 4?"
    - "Latest AI news"
    - "Current weather"
    - "Search for Python tutorials"
    3. GENERAL: The user is asking a general knowledge question, coding help, or greeting you. (e.g., "Hi", "Write a python script", "What is the capital of France?").

    User Query: "{query}"
    
    Category Name (RAG, TOOL, or GENERAL):"""

    response = generate_response(prompt)

    clean_category = response.strip().upper()
    for valid_cat in ["RAG", "TOOL", "GENERAL"]:
        if valid_cat in clean_category:
            return valid_cat
            
    return "GENERAL"


def route_query(query: str):

    category = classify_query(query)

    rag_decision = should_use_rag(query)

    use_rag = rag_decision["use_rag"]
    retrieval_score = rag_decision["score"]

    print(f"Query: {query}")
    print(f"Retrieval Score: {retrieval_score}")

    if category == "TOOL":

        tool_response = handle_tool_query(query)

    
        return{      
            "query": query,
            "route": "TOOL",
            "agent": "Tool Agent",
            "retrieval_score": None,
            "tool_used": tool_response["tool_used"],
            "retrieved_chunks": [],
            "final_answer": str(tool_response["output"])
        }

    if use_rag:

        rag_response = handle_rag_query(query)

        return{
            "query": rag_response["query"],
            "route": "RAG",
            "agent": "Retriever Agent",
            "retrieval_score": retrieval_score,
            "tool_used": None,
            "retrieved_chunks": rag_response["retrieved_chunks"],
            "final_answer": rag_response["final_answer"]
        }

    general_response = handle_general_query(query)


    return{
        "query": general_response["query"],
        "route": "GENERAL",
        "agent": "General Agent",
        "retrieval_score": None,
        "tool_used": None,
        "retrieved_chunks": [],
        "final_answer": general_response["final_answer"]
    }

def should_use_rag(query: str):

    results = retrieve_with_scores(query, k=2)

    if not results:
        return {
            "use_rag": False,
            "score": None
        }

    _, score = results[0]


    return {
        "use_rag": score < SIMILARITY_THRESHOLD,
        "score": float(score)
    }