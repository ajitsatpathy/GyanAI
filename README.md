# GyanAI - Local RAG Telegram Bot

GyanAI is a fully local, privacy-respecting Telegram bot designed to answer questions using verified local knowledge bases. It uses an offline Retrieval-Augmented Generation (RAG) architecture powered by locally running Large Language Models (LLMs) and Vector Databases. 

The initial topic provided is the **Bhagavad Gita**. Additional topics can be added through a configuration-driven approach without requiring code modifications.

## Features
- **Fully Local AI**: Uses Ollama for local LLM inference and HuggingFace sentence-transformers for local embeddings. No cloud APIs required.
- **Telegram Bot Interface**: Easy-to-use bot for querying information.
- **RAG Architecture**: Uses FAISS vector store to retrieve context-aware answers grounded only in verified documents.
- **Multi-Topic Support**: Dynamically switch between multiple topics (e.g., Bhagavad Gita, Ramayana) based on configuration.
- **Conversation Memory**: Maintains user-specific short-term memory using SQLite.
- **Hardware Efficient**: Optimized for local CPUs, Apple Silicon (M-series), and tested for potential Raspberry Pi 4 compatibility.

## Prerequisites
- Python 3.11+
- Ollama installed and running locally.
- Telegram Bot Token (from BotFather).

## Quick Start (macOS/Linux)

1. **Clone the repository** (if applicable) or navigate to the project directory.

2. **Create a virtual environment and install dependencies**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and fill in your details:
   ```bash
   cp .env.example .env
   # Edit .env and set your TELEGRAM_BOT_TOKEN and TELEGRAM_ALLOWED_USER_IDS
   ```

4. **Install Ollama and Pull Models**:
   - Install [Ollama](https://ollama.com/)
   - Pull the default small model:
     ```bash
     ollama pull qwen2.5:1.5b
     ```
   *(You can change the model in `.env`)*

5. **Verify Setup**:
   ```bash
   python scripts/check_models.py
   ```

6. **Add Knowledge Base Documents**:
   Place PDF, TXT, MD, or JSON files into the configured topic directory. E.g., `data/topics/bhagavad_gita/`.

7. **Ingest Documents**:
   ```bash
   python scripts/ingest_documents.py
   ```

8. **Run the Bot**:
   ```bash
   python src/main.py
   ```

## Telegram Commands
- `/start` - Start interacting with the bot.
- `/topics` - List all available knowledge bases.
- `/select <topic_id>` - Select a specific topic to ask questions about.
- `/clear` - Clear conversation memory.
- `/help` - Show available commands.
- `/admin_status` (Admin only) - Check bot status.
- `/admin_reindex` (Admin only) - Rebuild indexes in the background.

## Adding New Topics
1. Add a new entry to `config/topics.json`.
2. Create the corresponding directory in `data/topics/`.
3. Add source documents to the new directory.
4. Run `python scripts/ingest_documents.py`.

## Limitations
- Quality depends heavily on the chosen local LLM and the completeness of the ingested source documents.
- Small models (1.5b - 3b parameters) may occasionally require clearer prompting.

See the `docs/` folder for more detailed architecture and installation guides for specific platforms.
