# Delphi Multi-Agent RAG Assistant

An intelligent multi-agent AI research assistant capable of dynamically routing user queries, performing Retrieval-Augmented Generation (RAG), invoking tools, and handling conversational follow-up questions with contextual query rewriting.

Built using a modular FastAPI backend and an interactive Streamlit frontend.

---

# 🏗 Architecture Diagram

![Architecture Diagram](./architecture2.png)

**Key Flow:**
1. **Query Rewriter** → Resolves pronouns and context from chat history
2. **Coordinator** → Classifies query + runs similarity check
3. **Routing** → Decides between **Retriever Agent**, **Tool Agent**, or **General Agent**
4. **Execution** → Specialized handling with full transparency
5. **Output** → Final answer + orchestration details (route, agent, retrieval score, chunks)

---

# 🚀 Overview

Traditional chatbot systems often rely on a single prompt pipeline for every type of query. This project was designed to instead simulate a lightweight AI orchestration system where different agents specialize in different responsibilities.

---
## 🧠 Key Design Decisions

- **Hybrid Routing (My Strongest Feature)**  
  LLM-based classification + vector similarity threshold (`should_use_rag()`). This avoids the common pitfall of *always calling RAG*, saving tokens and reducing irrelevant context noise.

- **Query Rewriting for Follow-ups**  
  Handles conversational context (e.g., "What else does it say?" or "Summarize that last point").

- **FAISS + DuckDB Hybrid**  
  FAISS for fast vector search + DuckDB for persistent chunk metadata (source, page number). Clean separation of concerns.

- **Full Transparency**  
  The Streamlit UI shows exactly which agent was used, the retrieval score, and the actual chunks retrieved — building trust with the user.
---

# 🛠 Tech Stack

## Backend
- FastAPI
- Python
- LangChain

## AI / RAG
- OpenRouter
- SentenceTransformers
- FAISS
- DuckDB

## Frontend
- Streamlit

---

# 🧠 System Architecture

The system is divided into specialized layers:

## 1. Query Rewriter
Handles conversational follow-up questions by converting contextual references into standalone searchable queries.

Example:
- User: “Explain transformers”
- User: “Summarize that simply”

The rewriting layer resolves “that” into the actual previous topic before routing.

---

## 2. Coordinator Agent
Acts as the central orchestration layer.

Responsibilities:
- Query classification
- Tool detection
- Similarity evaluation
- Conditional routing
- Agent selection

The coordinator dynamically decides whether the query should be handled by:
- Retriever Agent
- Tool Agent
- General Agent

---

## 3. Retriever Agent
Handles Retrieval-Augmented Generation (RAG).

Pipeline:
- semantic similarity search
- top-k retrieval
- context injection
- grounded response generation

The Retriever Agent uses:
- FAISS for vector similarity search
- DuckDB for metadata persistence

---

## 4. Tool Agent
Responsible for structured tool invocation.

Current tools:
- Calculator
- Mock Web Search

The Tool Agent extracts structured commands and executes the appropriate utility before returning the result.

---

## 5. General Agent
Handles:
- open-ended reasoning
- general conversational queries
- fallback responses

This agent directly interacts with the LLM through OpenRouter.

---

# 🔍 Conditional RAG + Query Rewriting

The coordinator avoids unnecessary RAG calls by combining LLM classification with a FAISS similarity score check (`should_use_rag()`). If the top retrieval score exceeds `SIMILARITY_THRESHOLD`, the query is rerouted to the General Agent — preventing irrelevant context from polluting the prompt.

Follow-up queries (e.g. *"Explain it more simply"*) are rewritten into standalone queries before routing, preserving conversational continuity without stateful memory.

---

# ⚖️ Design Decisions & Tradeoffs

## Why Multi-Agent Architecture?
Separating responsibilities into specialized agents improves:
- modularity
- maintainability
- routing clarity
- extensibility

Instead of overloading a single prompt with all logic, each agent focuses on a dedicated task.

---

## Why Conditional RAG?
Always calling RAG can:
- increase latency
- introduce irrelevant context
- reduce response quality

Conditional retrieval allows the system to intelligently determine when document retrieval is actually useful.

---

## Why FAISS?
FAISS was selected as a lightweight local vector database optimized for fast semantic similarity search and prototype-scale RAG systems.

---

## Why DuckDB?
DuckDB provides a simple embedded analytical database for storing:
- chunk metadata
- source tracking
- document information

This separation mimics more production-oriented architecture patterns.

---

## Why Streamlit Instead of React?
The focus of this project was AI orchestration and backend system design rather than frontend engineering.

Streamlit enabled:
- rapid prototyping
- fast iteration
- easier demo preparation
- transparent visualization of orchestration metrics

---

## Tool Parsing Tradeoff
The Tool Agent currently relies on lightweight JSON/string parsing rather than native function-calling APIs.

This design was chosen to:
- simplify inference
- reduce orchestration complexity
- maintain compatibility with lightweight OpenRouter models

Future versions could integrate native tool-calling APIs for stronger reliability.


---

## ⚠️ Known Limitations

- **Mock Web Search** — The web search tool returns pre-defined static responses. It does not perform real-time internet searches. A production version would integrate a live search API such as SerpAPI or Tavily.

- **Single-user, no authentication** — The system has no user sessions or auth layer. All users share the same knowledge base and FAISS index. A production deployment would isolate data per user.

- **PDF-only ingestion** — The RAG pipeline currently supports only PDF files. Extending it to support `.txt`, `.md`, or `.docx` would broaden usability.

- **No persistent conversation memory** — Chat history is managed client-side in Streamlit session state and passed as a plain string. If the page refreshes, history is lost. A proper memory layer (e.g., Redis or a database) would fix this.

- **Similarity threshold is hardcoded** — The `SIMILARITY_THRESHOLD = 1.3` in `config.py` was set manually through testing. It may not generalise well across very different document types without recalibration.

---

# 📂 Project Structure

```bash
project/
│
├── app/
│   ├── agents/
│   ├── rag/
│   ├── tools/
│   ├── config.py
│   └── main.py
│
├── frontend/
│   └── streamlit_app.py
│
├── uploads/
├── faiss_index/
├── data/
├── requirements.txt
└── README.md
```

---

# ⚙️ Setup Instructions

## 1. Clone Repository

```bash
git clone <delphi-RAG-caseStudy>
cd delphi-RAG-caseStudy
```

---

## 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate environment:

### Windows
```bash
venv\Scripts\activate
```

### Mac/Linux
```bash
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=your_api_key
MODEL_NAME=your_model_name
```

---

## 5. Run FastAPI Backend

```bash
uvicorn app.main:app --reload
```

---

## 6. Run Streamlit Frontend

```bash
streamlit run frontend/streamlit_app.py
```

---

# 🧪 Evaluation Dataset

The following test queries were used to validate routing accuracy and orchestration behavior.

| Query | Expected Route |
|---|---|
| Hello, I need help studying today | GENERAL |
| What is 154 divided by 7? | TOOL |
| What are the latest developments in AI agents? | TOOL |
| Based on the uploaded document, explain spatial resolution | RAG |
| Upload tech PDF → Ask: “What is chocolate cake recipe?” | GENERAL (Threshold Fallback) |
| Summarize that last point simply | Contextual Query Rewrite |

---

# 📸 Screenshots

## 1. Main Conversational Interface

![Main UI](./uiSS.png)

Interactive Streamlit frontend displaying:
- conversational chat interface
- orchestration metrics
- document upload system

---

## 2. RAG Execution & Retrieval Transparency

![RAG Transparency](./ragSS.png)

Retriever Agent displaying:
- retrieved chunks
- retrieval transparency
- similarity-driven context grounding

---

## 3. Tool Agent Execution

![Tool Execution](./toolSS.png)

Tool Agent invoking structured utilities such as:
- calculator execution
- web-search routing

---
