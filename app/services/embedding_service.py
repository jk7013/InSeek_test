"""
임베딩 서비스
"""

from typing import List
from loguru import logger

from app.core.config import settings


class EmbeddingService:
    """임베딩 서비스 클래스"""
    
    def __init__(self):
        self.model_name = settings.EMBEDDING_MODEL
        self.device = settings.EMBEDDING_DEVICE
        self.model = None
        self._initialize_model()
    
    def _initialize_model(self):
        """임베딩 모델 초기화"""
        try:
            from sentence_transformers import SentenceTransformer
            
            self.model = SentenceTransformer(
                self.model_name,
                device=self.device
            )
            logger.info(f"Embedding model initialized: {self.model_name}")
            
        except Exception as e:
            logger.error(f"Embedding model initialization failed: {e}")
            raise
    
    async def embed_text(self, text: str) -> List[float]:
        """텍스트 임베딩 생성"""
        try:
            embedding = self.model.encode(text)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Text embedding failed: {e}")
            raise
    
    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """여러 텍스트 임베딩 생성"""
        try:
            embeddings = self.model.encode(texts)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Texts embedding failed: {e}")
            raise


