import os
import yaml
from pydantic import BaseModel, Field
from typing import List
from dotenv import load_dotenv

load_dotenv()

class AppSettings(BaseModel):
    name: str = "GyanAI"
    version: str = "1.0.0"

class LLMSettings(BaseModel):
    chunk_size: int = 1000
    chunk_overlap: int = 200
    retrieval_k: int = 4

class MemorySettings(BaseModel):
    max_history: int = 10
    cleanup_days: int = 7

class PerformanceSettings(BaseModel):
    max_concurrent_requests: int = 5
    request_timeout: int = 60

class Config(BaseModel):
    telegram_bot_token: str = Field(default_factory=lambda: os.getenv("TELEGRAM_BOT_TOKEN", ""))
    telegram_allowed_user_ids: List[int] = Field(default_factory=lambda: [int(x) for x in os.getenv("TELEGRAM_ALLOWED_USER_IDS", "").split(",") if x.strip()])
    admin_user_ids: List[int] = Field(default_factory=lambda: [int(x) for x in os.getenv("ADMIN_USER_IDS", "").split(",") if x.strip()])
    
    ollama_base_url: str = Field(default_factory=lambda: os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"))
    llm_model: str = Field(default_factory=lambda: os.getenv("LLM_MODEL", "qwen2.5:1.5b"))
    embedding_model: str = Field(default_factory=lambda: os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2"))
    
    db_path: str = Field(default_factory=lambda: os.getenv("DB_PATH", "data/database/conversations.db"))
    index_base_path: str = Field(default_factory=lambda: os.getenv("INDEX_BASE_PATH", "data/indexes"))
    topics_config_path: str = Field(default_factory=lambda: os.getenv("TOPICS_CONFIG_PATH", "config/topics.json"))
    
    temperature: float = Field(default_factory=lambda: float(os.getenv("TEMPERATURE", "0.3")))
    max_tokens: int = Field(default_factory=lambda: int(os.getenv("MAX_TOKENS", "512")))
    
    app: AppSettings = Field(default_factory=AppSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    memory: MemorySettings = Field(default_factory=MemorySettings)
    performance: PerformanceSettings = Field(default_factory=PerformanceSettings)

def load_config(yaml_path: str = "config/settings.yaml") -> Config:
    config_dict = {}
    if os.path.exists(yaml_path):
        with open(yaml_path, 'r', encoding='utf-8') as f:
            yaml_config = yaml.safe_load(f)
            if yaml_config:
                config_dict.update(yaml_config)
    
    return Config(**config_dict)

settings = load_config()
