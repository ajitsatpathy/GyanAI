from langchain_community.llms import Ollama
from src.config import settings
from src.logger_config import setup_logger

logger = setup_logger(__name__)

class LLMService:
    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.llm_model
        logger.info(f"Initializing LLM Service with model: {self.model} at {self.base_url}")
        
        self.llm = Ollama(
            base_url=self.base_url,
            model=self.model,
            temperature=settings.temperature,
            num_predict=settings.max_tokens,
            # CPU thread count and memory limits can be managed directly via Ollama
            # but we can pass basic options here if needed.
        )

    def get_llm(self) -> Ollama:
        return self.llm
