from typing import Dict, Tuple
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from src.topic_manager import TopicManager
from src.llm_service import LLMService
from src.embedding_service import EmbeddingService
from src.vector_store import VectorStoreManager
from src.config import settings
from src.logger_config import setup_logger

logger = setup_logger(__name__)

class RAGService:
    def __init__(self):
        self.topic_manager = TopicManager()
        self.llm_service = LLMService()
        self.embedding_service = EmbeddingService()
        self.vector_store_manager = VectorStoreManager(self.embedding_service)
        
        self.llm = self.llm_service.get_llm()
        self._stores = {}
        
        self.prompt_template = ChatPromptTemplate.from_template(
            "You are a helpful assistant answering questions based on a specific knowledge base.\n"
            "Use the following pieces of retrieved context to answer the question.\n"
            "If the information is not in the context, say 'I couldn't find sufficient information in the selected knowledge base to answer this question.'\n"
            "Do not fabricate or hallucinate information. If referring to a specific verse or chapter, make sure it is exactly as provided in the context.\n\n"
            "Context:\n{context}\n\n"
            "Question: {input}\n\n"
            "Answer:"
        )

    def _get_retriever(self, topic_id: str):
        if topic_id in self._stores:
            return self._stores[topic_id].as_retriever(search_kwargs={"k": settings.llm.retrieval_k})
            
        topic = self.topic_manager.get_topic(topic_id)
        if not topic:
            logger.error(f"Topic {topic_id} not found.")
            return None
            
        store = self.vector_store_manager.load(topic.index_path)
        if not store:
            logger.error(f"Could not load index for topic {topic_id}")
            return None
            
        self._stores[topic_id] = store
        return store.as_retriever(search_kwargs={"k": settings.llm.retrieval_k})

    def ask(self, topic_id: str, question: str) -> Tuple[str, list]:
        logger.info(f"Answering question for topic {topic_id}: {question}")
        
        retriever = self._get_retriever(topic_id)
        if not retriever:
            return "Knowledge base for this topic is currently unavailable. Please ask the administrator to run the ingestion process.", []

        document_chain = create_stuff_documents_chain(self.llm, self.prompt_template)
        retrieval_chain = create_retrieval_chain(retriever, document_chain)

        response = retrieval_chain.invoke({"input": question})
        
        answer = response.get("answer", "")
        source_docs = response.get("context", [])
        
        return answer, source_docs
