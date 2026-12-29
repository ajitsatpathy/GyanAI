# GyanAI Architecture

GyanAI follows a modular Retrieval-Augmented Generation (RAG) architecture tailored for local, privacy-centric execution without relying on cloud APIs.

## High-Level Flow
1. **User Request**: User sends a message via Telegram.
2. **Telegram Bot Layer**: Intercepts the message, checks authorization, and identifies the selected knowledge topic from the user's session.
3. **Retrieval Layer**: 
   - Converts the user's question into embeddings using local HuggingFace models (`sentence-transformers`).
   - Searches the local FAISS vector store corresponding to the selected topic.
   - Retrieves the top-K relevant document chunks.
4. **Generation Layer**:
   - Constructs a prompt containing the user's question and the retrieved context.
   - Sends the prompt to a locally running LLM (via Ollama).
   - Generates an answer strictly grounded in the provided context.
5. **Response Delivery**: The generated answer, along with cited sources (e.g., chapter/verse numbers), is sent back to the user via Telegram.

## Core Components
- **`main.py`**: Entry point for the application.
- **`telegram_bot.py`**: Manages the `python-telegram-bot` application lifecycle, routing, and user permissions.
- **`rag_service.py`**: Orchestrates the interaction between the Vector Store and the LLM using LangChain.
- **`topic_manager.py`**: Reads `topics.json` and manages the dynamic loading of different knowledge bases.
- **`document_indexer.py` & `document_loader.py`**: Handles parsing of PDF/TXT/MD/JSON files, chunking, and creating FAISS indexes.
- **`llm_service.py`**: Abstraction over the Ollama API using LangChain.
- **`conversation_manager.py`**: SQLite-based memory system to keep track of user contexts and rate-limiting.

## Data Structure Example (JSON Ingestion)
To maintain strict referencing (e.g., Bhagavad Gita verses), structured JSON ingestion is supported:

```json
[
  {
    "chapter": 2,
    "verse": 47,
    "translation": "You have a right to perform your prescribed duty, but you are not entitled to the fruits of action.",
    "explanation": "This verse teaches Karma Yoga...",
    "source": "Bhagavad Gita As It Is"
  }
]
```
During retrieval, these metadata fields (`chapter`, `verse`, `source`) are preserved and appended to the final Telegram message.
