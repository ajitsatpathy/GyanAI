# AI Agent Instructions for GyanAI

This file provides context for future AI coding assistants (like Gemini, GitHub Copilot, Cursor, etc.) to understand the architectural constraints and development patterns of the GyanAI project.

## Core Directives

1. **Local-First Mandate**: Do NOT introduce dependencies on cloud-based LLMs or embedding APIs (e.g., OpenAI, Anthropic, Cohere). All intelligence must run locally via Ollama or HuggingFace transformers.
2. **Configuration-Driven Topics**: The application is designed to support multiple topics without changing Python code. If asked to "add a new topic", guide the user to modify `config/topics.json` and place documents in the `data/topics/` directory. Do not hardcode new topics into Python files.
3. **Hardware Constraints**: The application is intended to be runnable on resource-constrained devices like macOS laptops and Raspberry Pi 4. Avoid heavy frameworks if lightweight alternatives exist (e.g., FAISS is preferred over running a heavy separate Vector DB service like Milvus unless requested).
4. **No Hallucination allowed in RAG**: The system prompt in `src/rag_service.py` strictly tells the LLM not to invent information. Do not change this prompt to allow creative guessing for factual queries (e.g., Bhagavad Gita verses).
5. **Privacy**: Ensure user IDs and Telegram tokens are never logged. Conversation history is kept local in SQLite and should be periodically cleaned up.

## Key Files to Know
- `src/config.py`: Centralized configuration loading using Pydantic and `.env`.
- `src/telegram_bot.py`: The presentation layer. All Telegram interaction happens here.
- `src/rag_service.py`: The core logic combining retrieval and generation.
- `src/document_indexer.py`: The ingestion pipeline.

## When adding features
- **New File Formats**: Modify `src/document_loader.py` to add new LangChain document loaders.
- **Multilingual Support**: If adding support for other languages, suggest updating the embedding model in `.env` to a multilingual one (e.g., `paraphrase-multilingual-MiniLM-L12-v2`).
- **Memory Optimization**: If optimizing for Raspberry Pi, focus on `src/llm_service.py` (Ollama parameters) and `src/document_indexer.py` (chunk sizes).
