import streamlit as st
import requests

st.set_page_config(
    page_title="Delphi Multi-Agent RAG",
    layout="wide"
)

if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar
st.sidebar.title("Document Upload")

uploaded_file = st.sidebar.file_uploader(
    "Upload PDF",
    type=["pdf"]
)
if uploaded_file is not None:

    if st.sidebar.button("Upload Document"):

        with st.sidebar.spinner("Uploading and processing..."):

            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file,
                    "application/pdf"
                )
            }

            response = requests.post(
                "http://127.0.0.1:8000/upload",
                files=files
            )

            result = response.json()

            st.sidebar.success("Document uploaded successfully!")

            st.sidebar.info(
                f"""
                File: {result['filename']}

                Total Chunks: {result['ingestion_result']['total_chunks']}
                """
            )
st.sidebar.divider()

st.sidebar.subheader("Uploaded Documents")

documents_response = requests.get(
    "http://127.0.0.1:8000/documents"
)
documents = documents_response.json()["documents"]

if documents:
    for doc in documents:
        st.sidebar.write(f"• {doc}")
else:
    st.sidebar.caption("No documents uploaded")

st.sidebar.divider()

if st.sidebar.button("Clear Knowledge Base"):

    response = requests.delete(
        "http://127.0.0.1:8000/reset"
    )

    result = response.json()

    st.session_state.messages = []

    st.sidebar.success(
        result["message"]
    )

    st.rerun()



st.title("Delphi Multi-Agent RAG Research Assistant")

st.markdown(
    "AI Research Assistant with Multi-Agent Routing, RAG, and Tool Usage"
)
st.divider()
query = st.text_input("Ask a question")

if st.button("Submit"):

    if query.strip() == "":
        st.warning("Please enter a query.")
    else:

        with st.spinner("Thinking..."):

            recent_history = " ".join([m["query"] for m in st.session_state.messages[-2:]])
            response = requests.post(
                "http://127.0.0.1:8000/ask",
                json={
                    "query": query,
                    "history":recent_history,
                }
            )

            data = response.json()

            st.session_state.messages.append({
                "query": query,
                "response": data
            })



for message in reversed(st.session_state.messages):

    response = message["response"]

    st.divider()

    # User Query
    st.subheader("User Query")
    st.info(message["query"])

    # Final Answer
    st.subheader("Final Answer")
    st.markdown(response["final_answer"])

    # Orchestration Details
    st.divider()

    st.subheader("Orchestration Details")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Route", response["route"])

    with col2:
        st.metric("Agent", response["agent"])

    with col3:
        st.metric(
            "Tool Used",
            response["tool_used"]
            if response["tool_used"]
            else "None"
        )

    with col4:
        if response["retrieval_score"] is not None:

            st.metric(
                "Retrieval Score",
                round(response["retrieval_score"], 3)
            )
        

    # Retrieved Chunks
    if response["retrieved_chunks"]:

        st.subheader("Retrieved Chunks")

        for i, chunk in enumerate(
            response["retrieved_chunks"],
            start=1
        ):

            with st.expander(
                f"Retrieved Context {i}"
            ):

                if isinstance(chunk, dict):

                    st.write(
                        chunk.get("content", "")
                    )

                    if chunk.get("source"):

                        st.caption(
                            f"Source: {chunk['source']}"
                        )

                else:
                    st.write(chunk)
    