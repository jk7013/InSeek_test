"""
InSeek 환경 설정 관리
"""

import os
from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """애플리케이션 설정"""
    
    # =============================================================================
    # 기본 설정
    # =============================================================================
    APP_NAME: str = "InSeek"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = Field(default=True, env="DEBUG")
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    
    # =============================================================================
    # LLM 설정
    # =============================================================================
    LLM_TYPE: str = Field(default="api", env="LLM_TYPE")  # local 또는 api
    
    # 로컬 LLM 설정 (Qwen 2.5 32B)
    QWEN_MODEL_PATH: Optional[str] = Field(default=None, env="QWEN_MODEL_PATH")
    LOCAL_LLM_DEVICE: str = Field(default="cuda", env="LOCAL_LLM_DEVICE")
    LOCAL_LLM_MAX_LENGTH: int = Field(default=4096, env="LOCAL_LLM_MAX_LENGTH")
    LOCAL_LLM_TEMPERATURE: float = Field(default=0.7, env="LOCAL_LLM_TEMPERATURE")
    
    # API LLM 설정
    OPENAI_API_KEY: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    OPENAI_MODEL: str = Field(default="gpt-4-turbo-preview", env="OPENAI_MODEL")
    OPENAI_TEMPERATURE: float = Field(default=0.7, env="OPENAI_TEMPERATURE")
    OPENAI_MAX_TOKENS: int = Field(default=4096, env="OPENAI_MAX_TOKENS")
    
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")
    ANTHROPIC_MODEL: str = Field(default="claude-3-sonnet-20240229", env="ANTHROPIC_MODEL")
    
    # Google Gemini API 설정
    GEMINI_API_KEY: Optional[str] = Field(default=None, env="GEMINI_API_KEY")
    GEMINI_MODEL: str = Field(default="gemini-2.0-flash", env="GEMINI_MODEL")
    GEMINI_TEMPERATURE: float = Field(default=0.7, env="GEMINI_TEMPERATURE")
    GEMINI_MAX_TOKENS: int = Field(default=4096, env="GEMINI_MAX_TOKENS")
    
    # =============================================================================
    # 데이터베이스 설정
    # =============================================================================
    # PostgreSQL
    POSTGRES_DB: str = Field(default="inseek", env="POSTGRES_DB")
    POSTGRES_USER: str = Field(default="admin", env="POSTGRES_USER")
    POSTGRES_PASSWORD: str = Field(default="password", env="POSTGRES_PASSWORD")
    POSTGRES_HOST: str = Field(default="localhost", env="POSTGRES_HOST")
    POSTGRES_PORT: int = Field(default=5432, env="POSTGRES_PORT")
    
    @property
    def DATABASE_URL(self) -> str:
        """PostgreSQL 데이터베이스 URL"""
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    REDIS_TTL: int = Field(default=3600, env="REDIS_TTL")
    
    # Qdrant
    QDRANT_HOST: str = Field(default="localhost", env="QDRANT_HOST")
    QDRANT_API_KEY: Optional[str] = Field(default=None, env="QDRANT_API_KEY")
    
    # =============================================================================
    # 벡터 데이터베이스 설정
    # =============================================================================
    EMBEDDING_MODEL: str = Field(default="BAAI/bge-m3", env="EMBEDDING_MODEL")
    EMBEDDING_DEVICE: str = Field(default="cuda", env="EMBEDDING_DEVICE")
    EMBEDDING_DIMENSION: int = Field(default=1024, env="EMBEDDING_DIMENSION")
    
    VECTOR_SEARCH_TOP_K: int = Field(default=10, env="VECTOR_SEARCH_TOP_K")
    VECTOR_SEARCH_THRESHOLD: float = Field(default=0.7, env="VECTOR_SEARCH_THRESHOLD")
    
    # =============================================================================
    # 공공데이터 API 설정
    # =============================================================================
    PUBLIC_DATA_API_KEY: Optional[str] = Field(default=None, env="PUBLIC_DATA_API_KEY")
    DATA_COLLECTION_BATCH_SIZE: int = Field(default=100, env="DATA_COLLECTION_BATCH_SIZE")
    DATA_COLLECTION_DELAY: int = Field(default=1, env="DATA_COLLECTION_DELAY")
    
    # =============================================================================
    # Slack 연동 설정
    # =============================================================================
    SLACK_BOT_TOKEN: Optional[str] = Field(default=None, env="SLACK_BOT_TOKEN")
    SLACK_APP_TOKEN: Optional[str] = Field(default=None, env="SLACK_APP_TOKEN")
    SLACK_CHANNEL_ID: Optional[str] = Field(default=None, env="SLACK_CHANNEL_ID")
    
    # =============================================================================
    # Confluence 연동 설정
    # =============================================================================
    CONFLUENCE_BASE_URL: Optional[str] = Field(default=None, env="CONFLUENCE_BASE_URL")
    CONFLUENCE_USERNAME: Optional[str] = Field(default=None, env="CONFLUENCE_USERNAME")
    CONFLUENCE_API_TOKEN: Optional[str] = Field(default=None, env="CONFLUENCE_API_TOKEN")
    
    # =============================================================================
    # 국가법령센터 설정
    # =============================================================================
    LAW_CENTER_DOWNLOAD_DIR: str = Field(default="./data/laws", env="LAW_CENTER_DOWNLOAD_DIR")
    LAW_CENTER_BATCH_SIZE: int = Field(default=10, env="LAW_CENTER_BATCH_SIZE")
    
    # =============================================================================
    # CORS 설정
    # =============================================================================
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        env="CORS_ORIGINS"
    )
    
    # =============================================================================
    # 로깅 설정
    # =============================================================================
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FORMAT: str = Field(default="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    
    # =============================================================================
    # 보안 설정
    # =============================================================================
    SECRET_KEY: str = Field(default="your-secret-key-here", env="SECRET_KEY")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # =============================================================================
    # 모니터링 설정
    # =============================================================================
    ENABLE_METRICS: bool = Field(default=True, env="ENABLE_METRICS")
    METRICS_PORT: int = Field(default=9090, env="METRICS_PORT")
    
    # =============================================================================
    # 캐싱 설정
    # =============================================================================
    CACHE_ENABLED: bool = Field(default=True, env="CACHE_ENABLED")
    CACHE_TTL: int = Field(default=3600, env="CACHE_TTL")
    
    # =============================================================================
    # 백그라운드 작업 설정
    # =============================================================================
    MAX_WORKERS: int = Field(default=4, env="MAX_WORKERS")
    WORKER_TIMEOUT: int = Field(default=300, env="WORKER_TIMEOUT")
    
    # =============================================================================
    # 파일 업로드 설정
    # =============================================================================
    MAX_FILE_SIZE: int = Field(default=10 * 1024 * 1024, env="MAX_FILE_SIZE")  # 10MB
    ALLOWED_FILE_TYPES: List[str] = Field(
        default=[".pdf", ".docx", ".txt", ".md"],
        env="ALLOWED_FILE_TYPES"
    )
    
    # =============================================================================
    # 벡터 검색 설정
    # =============================================================================
    VECTOR_COLLECTION_NAME: str = Field(default="inseek_documents", env="VECTOR_COLLECTION_NAME")
    VECTOR_INDEX_TYPE: str = Field(default="HNSW", env="VECTOR_INDEX_TYPE")
    VECTOR_METRIC: str = Field(default="COSINE", env="VECTOR_METRIC")
    
    # =============================================================================
    # 에이전트 설정
    # =============================================================================
    AGENT_MAX_ITERATIONS: int = Field(default=10, env="AGENT_MAX_ITERATIONS")
    AGENT_TIMEOUT: int = Field(default=300, env="AGENT_TIMEOUT")
    AGENT_MEMORY_SIZE: int = Field(default=1000, env="AGENT_MEMORY_SIZE")
    
    # =============================================================================
    # 워크플로우 설정
    # =============================================================================
    WORKFLOW_MAX_DURATION: int = Field(default=3600, env="WORKFLOW_MAX_DURATION")
    WORKFLOW_RETRY_ATTEMPTS: int = Field(default=3, env="WORKFLOW_RETRY_ATTEMPTS")
    WORKFLOW_RETRY_DELAY: int = Field(default=60, env="WORKFLOW_RETRY_DELAY")
    
    # =============================================================================
    # 알림 설정
    # =============================================================================
    NOTIFICATION_ENABLED: bool = Field(default=True, env="NOTIFICATION_ENABLED")
    NOTIFICATION_CHANNELS: List[str] = Field(
        default=["email", "slack"],
        env="NOTIFICATION_CHANNELS"
    )
    
    # =============================================================================
    # 성능 설정
    # =============================================================================
    MAX_CONCURRENT_REQUESTS: int = Field(default=100, env="MAX_CONCURRENT_REQUESTS")
    REQUEST_TIMEOUT: int = Field(default=30, env="REQUEST_TIMEOUT")
    RATE_LIMIT_PER_MINUTE: int = Field(default=1000, env="RATE_LIMIT_PER_MINUTE")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"  # 추가 환경 변수 무시


# 전역 설정 인스턴스
settings = Settings()

