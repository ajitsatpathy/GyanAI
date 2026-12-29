from langchain_huggingface import HuggingFaceEmbeddings
from src.config import settings
from src.logger_config import setup_logger

logger = setup_logger(__name__)

class EmbeddingService:
    def __init__(self):
        self.model_name = settings.embedding_model
        logger.info(f"Initializing Embedding Service with model: {self.model_name}")
        self.embeddings = HuggingFaceEmbeddings(
            model_name=self.model_name,
            model_kwargs={'device': 'cpu'},  # For RP4 compatibility and general local usage
            encode_kwargs={'normalize_embeddings': True}
        )

    def get_embeddings(self) -> HuggingFaceEmbeddings:
        return self.embeddings
