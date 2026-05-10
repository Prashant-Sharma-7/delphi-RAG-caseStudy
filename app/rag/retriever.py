from app.rag.vector_store import load_vector_store


def retrieve_chunks(query: str, k=3):

    vector_store = load_vector_store()

    if vector_store is None:
        return []

    retrieved_docs = vector_store.similarity_search(
        query=query,
        k=k
    )

    return retrieved_docs


def retrieve_with_scores(query: str, k=3):

    vector_store = load_vector_store()

    if vector_store is None:

        return []

    results = vector_store.similarity_search_with_score(
        query=query,
        k=k
    )

    return results