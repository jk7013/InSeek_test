"""
벡터 검색 서비스
"""

from typing import List, Dict, Optional
from loguru import logger

from app.core.config import settings


class VectorService:
    """벡터 검색 서비스 클래스"""
    
    def __init__(self):
        self.qdrant_client = None
        self._initialize_qdrant()
    
    def _initialize_qdrant(self):
        """Qdrant 클라이언트 초기화"""
        try:
            from qdrant_client import QdrantClient
            
            self.qdrant_client = QdrantClient(
                host=settings.QDRANT_HOST,
                port=settings.QDRANT_PORT,
                api_key=settings.QDRANT_API_KEY
            )
            logger.info("Qdrant client initialized")
            
        except Exception as e:
            logger.error(f"Qdrant initialization failed: {e}")
            raise
    
    async def search(
        self,
        query_embedding: List[float],
        category: Optional[str] = None,
        government: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict]:
        """벡터 검색"""
        try:
            # 필터 조건 구성
            filter_conditions = []
            
            if category:
                filter_conditions.append({
                    "key": "category",
                    "match": {"value": category}
                })
            
            if government:
                filter_conditions.append({
                    "key": "government", 
                    "match": {"value": government}
                })
            
            # 검색 실행
            search_results = self.qdrant_client.search(
                collection_name="documents",
                query_vector=query_embedding,
                query_filter={"must": filter_conditions} if filter_conditions else None,
                limit=limit
            )
            
            # 결과 변환
            results = []
            for result in search_results:
                results.append({
                    "id": result.id,
                    "score": result.score,
                    "payload": result.payload
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            raise
    
    async def add_documents(self, documents: List[Dict]):
        """문서 추가"""
        try:
            # 임시 구현
            logger.info(f"Adding {len(documents)} documents to vector store")
            
        except Exception as e:
            logger.error(f"Document addition failed: {e}")
            raise


