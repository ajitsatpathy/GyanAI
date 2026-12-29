from langchain.text_splitter import RecursiveCharacterTextSplitter
from src.topic_manager import TopicManager
from src.document_loader import DocumentLoader
from src.vector_store import VectorStoreManager
from src.embedding_service import EmbeddingService
from src.config import settings
from src.logger_config import setup_logger

logger = setup_logger(__name__)

class DocumentIndexer:
    def __init__(self):
        self.topic_manager = TopicManager()
        self.loader = DocumentLoader()
        self.embedding_service = EmbeddingService()
        self.vector_store_manager = VectorStoreManager(self.embedding_service)
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.llm.chunk_size,
            chunk_overlap=settings.llm.chunk_overlap,
            separators=["\n\n", "\n", " ", ""]
        )

    def index_topic(self, topic_id: str):
        topic = self.topic_manager.get_topic(topic_id)
        if not topic:
            logger.error(f"Topic {topic_id} not found.")
            return False

        logger.info(f"Starting indexing for topic: {topic.name}")
        
        documents = self.loader.load_directory(topic.documents_path)
        if not documents:
            logger.warning(f"No documents found for topic {topic.name} at {topic.documents_path}")
            return False

        chunks = self.text_splitter.split_documents(documents)
        logger.info(f"Split {len(documents)} documents into {len(chunks)} chunks.")

        self.vector_store_manager.create_and_save(chunks, topic.index_path)
        logger.info(f"Indexing completed for topic: {topic.name}")
        return True

    def index_all_enabled_topics(self):
        topics = self.topic_manager.get_all_topics(only_enabled=True)
        for topic in topics:
            self.index_topic(topic.id)
