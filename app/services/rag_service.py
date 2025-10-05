"""
RAG (Retrieval Augmented Generation) 서비스
"""

import time
from typing import List, Dict, Optional, Any
from loguru import logger

from app.core.config import settings
from app.services.llm_service import LLMService
from app.services.embedding_service import EmbeddingService
from app.services.vector_service import VectorService


class RAGService:
    """RAG 서비스 클래스"""
    
    def __init__(self):
        self.llm_service = LLMService()
        self.embedding_service = EmbeddingService()
        self.vector_service = VectorService()
    
    async def search(
        self,
        query: str,
        category: Optional[str] = None,
        government: Optional[str] = None,
        limit: int = 10,
        min_accuracy: float = 0.0
    ) -> Dict[str, Any]:
        """
        문서 검색
        
        Args:
            query: 검색 쿼리
            category: 카테고리 필터
            government: 지자체 필터
            limit: 결과 수 제한
            
        Returns:
            검색 결과
        """
        start_time = time.time()
        
        try:
            # 1. 쿼리 전처리 및 확장
            expanded_query = await self._expand_query(query)
            
            # 2. 임베딩 생성
            query_embedding = await self.embedding_service.embed_text(expanded_query)
            
            # 3. 벡터 검색
            search_results = await self.vector_service.search(
                query_embedding=query_embedding,
                category=category,
                government=government,
                limit=limit
            )
            
            # 4. 결과 후처리
            processed_results = await self._process_search_results(search_results)
            
            # 5. 정확도 필터링
            filtered_results = [
                result for result in processed_results 
                if result.get("score", 0.0) >= min_accuracy
            ]
            
            search_time = time.time() - start_time
            
            return {
                "documents": filtered_results,
                "total_count": len(filtered_results),
                "search_time": search_time,
                "average_accuracy": sum(r.get("accuracy", 0) for r in filtered_results) / len(filtered_results) if filtered_results else 0
            }
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise
    
    async def chat(
        self,
        query: str,
        category: Optional[str] = None,
        government: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        문서 기반 챗봇
        
        Args:
            query: 사용자 질문
            category: 카테고리 필터
            government: 지자체 필터
            
        Returns:
            챗봇 응답
        """
        try:
            # 1. 관련 문서 검색
            search_results = await self.search(
                query=query,
                category=category,
                government=government,
                limit=5
            )
            
            # 2. 컨텍스트 구성
            context = self._build_context(search_results["documents"])
            
            # 3. LLM 응답 생성
            response = await self.llm_service.generate_response(
                query=query,
                context=context
            )
            
            # 4. 소스 문서 추출
            sources = [doc.get("title", "Unknown") for doc in search_results["documents"][:3]]
            
            return {
                "answer": response,
                "sources": sources,
                "confidence": 0.85  # 임시 값
            }
            
        except Exception as e:
            logger.error(f"Chat failed: {e}")
            raise
    
    async def get_categories(self) -> List[str]:
        """검색 가능한 카테고리 목록 조회"""
        return [
            "행정일반",
            "복지보건", 
            "환경안전",
            "도시계획",
            "경제산업",
            "문화교육"
        ]
    
    async def get_governments(self) -> List[str]:
        """검색 가능한 지자체 목록 조회"""
        return [
            "서울", "부산", "대구", "인천", "광주",
            "수원", "창원", "전주", "포항", "천안"
        ]
    
    async def _expand_query(self, query: str) -> str:
        """쿼리 확장"""
        # 간단한 쿼리 확장 로직
        expanded_terms = {
            "세금": ["세금", "세무", "납세", "세율"],
            "복지": ["복지", "보험", "지원", "혜택"],
            "환경": ["환경", "오염", "보호", "친환경"],
            "건축": ["건축", "건설", "시설", "인허가"]
        }
        
        expanded_query = query
        for term, synonyms in expanded_terms.items():
            if term in query:
                expanded_query += " " + " ".join(synonyms)
        
        return expanded_query
    
    async def _process_search_results(self, results: List[Dict]) -> List[Dict]:
        """검색 결과 후처리 (정확도 정보 포함)"""
        processed_results = []
        
        for result in results:
            # payload에서 메타데이터 추출
            payload = result.get("payload", {})
            
            processed_result = {
                "id": result.get("id"),
                "title": payload.get("title", "제목 없음"),
                "content": payload.get("content", "")[:500] + "...",  # 내용 축약
                "government": payload.get("government", "N/A"),
                "category": payload.get("category", "N/A"),
                "score": result.get("score", 0.0),
                "accuracy": result.get("accuracy", 0.0),  # 백분율 정확도
                "confidence_level": result.get("confidence_level", "낮음"),
                "url": payload.get("url", ""),
                "date": payload.get("date", "")
            }
            processed_results.append(processed_result)
        
        return processed_results
    
    def _build_context(self, documents: List[Dict]) -> str:
        """컨텍스트 구성"""
        context_parts = []
        
        for doc in documents:
            context_part = f"제목: {doc.get('title', '')}\n"
            context_part += f"내용: {doc.get('content', '')}\n"
            context_part += f"지자체: {doc.get('government', '')}\n"
            context_part += f"카테고리: {doc.get('category', '')}\n"
            context_part += "---\n"
            context_parts.append(context_part)
        
        return "\n".join(context_parts)


