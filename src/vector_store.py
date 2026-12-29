import os
from typing import List, Optional
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from src.embedding_service import EmbeddingService
from src.logger_config import setup_logger

logger = setup_logger(__name__)

class VectorStoreManager:
    def __init__(self, embedding_service: EmbeddingService):
        self.embedding_service = embedding_service
        self.embeddings = self.embedding_service.get_embeddings()

    def create_and_save(self, documents: List[Document], save_path: str):
        if not documents:
            logger.warning("No documents provided to create vector store.")
            return

        logger.info(f"Creating vector store for {len(documents)} chunks...")
        vector_store = FAISS.from_documents(documents, self.embeddings)
        
        os.makedirs(save_path, exist_ok=True)
        vector_store.save_local(save_path)
        logger.info(f"Vector store saved to {save_path}")

    def load(self, index_path: str) -> Optional[FAISS]:
        if not os.path.exists(os.path.join(index_path, "index.faiss")):
            logger.warning(f"No valid index found at {index_path}")
            return None
            
        try:
            vector_store = FAISS.load_local(index_path, self.embeddings, allow_dangerous_deserialization=True)
            logger.info(f"Successfully loaded vector store from {index_path}")
            return vector_store
        except Exception as e:
            logger.error(f"Error loading vector store from {index_path}: {e}")
            return None
