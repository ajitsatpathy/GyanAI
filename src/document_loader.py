import os
import json
from typing import List
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredMarkdownLoader
from src.logger_config import setup_logger

logger = setup_logger(__name__)

class DocumentLoader:
    def __init__(self):
        pass

    def load_directory(self, directory_path: str) -> List[Document]:
        documents = []
        if not os.path.exists(directory_path):
            logger.warning(f"Directory not found: {directory_path}")
            return documents

        for root, _, files in os.walk(directory_path):
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    if file.endswith('.pdf'):
                        loader = PyPDFLoader(file_path)
                        documents.extend(loader.load())
                    elif file.endswith('.txt'):
                        loader = TextLoader(file_path, encoding='utf-8')
                        documents.extend(loader.load())
                    elif file.endswith('.md'):
                        loader = UnstructuredMarkdownLoader(file_path)
                        documents.extend(loader.load())
                    elif file.endswith('.json'):
                        docs = self._load_json(file_path)
                        documents.extend(docs)
                    else:
                        logger.debug(f"Unsupported file format ignored: {file}")
                except Exception as e:
                    logger.error(f"Error loading file {file_path}: {e}")
                    
        logger.info(f"Loaded {len(documents)} documents from {directory_path}")
        return documents

    def _load_json(self, file_path: str) -> List[Document]:
        docs = []
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
            # Assuming a structure where data is a list of items or a dict with items
            items = data if isinstance(data, list) else [data]
            for item in items:
                content = item.get("translation", "") + "\n" + item.get("explanation", "")
                if not content.strip():
                    content = str(item)
                    
                metadata = {k: v for k, v in item.items() if k not in ["translation", "explanation"]}
                metadata["source"] = file_path
                docs.append(Document(page_content=content, metadata=metadata))
                
        return docs
