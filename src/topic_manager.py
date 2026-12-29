import json
import os
from typing import Dict, List, Optional
from pydantic import BaseModel
from src.config import settings
from src.logger_config import setup_logger

logger = setup_logger(__name__)

class Topic(BaseModel):
    id: str
    name: str
    description: str
    enabled: bool
    documents_path: str
    index_path: str
    language: str

class TopicManager:
    def __init__(self):
        self.config_path = settings.topics_config_path
        self.topics: Dict[str, Topic] = {}
        self.load_topics()

    def load_topics(self):
        if not os.path.exists(self.config_path):
            logger.warning(f"Topics config not found at {self.config_path}")
            return

        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            for t_data in data.get("topics", []):
                topic = Topic(**t_data)
                self.topics[topic.id] = topic
            logger.info(f"Loaded {len(self.topics)} topics from config.")
        except Exception as e:
            logger.error(f"Error loading topics config: {e}")

    def get_all_topics(self, only_enabled: bool = True) -> List[Topic]:
        if only_enabled:
            return [t for t in self.topics.values() if t.enabled]
        return list(self.topics.values())

    def get_topic(self, topic_id: str) -> Optional[Topic]:
        return self.topics.get(topic_id)
