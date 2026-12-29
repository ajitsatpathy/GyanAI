import sys
import os
import requests

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import settings

def check_ollama():
    print(f"Checking Ollama at {settings.ollama_base_url}...")
    try:
        response = requests.get(f"{settings.ollama_base_url}/api/tags")
        if response.status_code == 200:
            models = response.json().get('models', [])
            model_names = [m.get('name') for m in models]
            print(f"Ollama is running. Available models: {model_names}")
            if any(settings.llm_model in m for m in model_names):
                print(f"✅ Target model '{settings.llm_model}' is available.")
            else:
                print(f"❌ Target model '{settings.llm_model}' is NOT found. Please run 'ollama pull {settings.llm_model}'.")
        else:
            print("❌ Ollama responded with an error.")
    except Exception as e:
        print(f"❌ Could not connect to Ollama: {e}")

def check_embeddings():
    print(f"\nChecking HuggingFace Embeddings model '{settings.embedding_model}'...")
    try:
        from src.embedding_service import EmbeddingService
        service = EmbeddingService()
        _ = service.get_embeddings()
        print(f"✅ Embedding model loaded successfully.")
    except Exception as e:
        print(f"❌ Error loading embedding model: {e}")

if __name__ == "__main__":
    check_ollama()
    check_embeddings()
