"""
RAG (Retrieval Augmented Generation) API 엔드포인트
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from loguru import logger

from app.services.rag_service import RAGService
from app.core.database import get_db

router = APIRouter()


class SearchRequestDTO(BaseModel):
    """검색 요청 모델"""
    query: str
    category: Optional[str] = None
    government: Optional[str] = None
    limit: int = 10


class SearchResponseDTO(BaseModel):
    """검색 응답 모델"""
    query: str
    results: List[dict]
    total_count: int
    search_time: float


@router.post("/search", response_model=SearchResponseDTO)
async def search_documents(request: SearchRequestDTO):
    """
    자치법규 문서 검색
    
    Args:
        request: 검색 요청
        
    Returns:
        검색 결과
    """
    try:
        rag_service = RAGService()
        results = await rag_service.search(
            query=request.query,
            category=request.category,
            government=request.government,
            limit=request.limit
        )
        
        return SearchResponseDTO(
            query=request.query,
            results=results["documents"],
            total_count=results["total_count"],
            search_time=results["search_time"]
        )
        
    except Exception as e:
        logger.error(f"Search failed: {e}")
        raise HTTPException(status_code=500, detail="검색 중 오류가 발생했습니다.")


@router.get("/categories")
async def get_categories():
    """
    검색 가능한 카테고리 목록 조회
    
    Returns:
        카테고리 목록
    """
    try:
        rag_service = RAGService()
        categories = await rag_service.get_categories()
        
        return {
            "categories": categories
        }
        
    except Exception as e:
        logger.error(f"Failed to get categories: {e}")
        raise HTTPException(status_code=500, detail="카테고리 조회 중 오류가 발생했습니다.")


@router.get("/governments")
async def get_governments():
    """
    검색 가능한 지자체 목록 조회
    
    Returns:
        지자체 목록
    """
    try:
        rag_service = RAGService()
        governments = await rag_service.get_governments()
        
        return {
            "governments": governments
        }
        
    except Exception as e:
        logger.error(f"Failed to get governments: {e}")
        raise HTTPException(status_code=500, detail="지자체 목록 조회 중 오류가 발생했습니다.")


@router.post("/chat")
async def chat_with_documents(request: dict):
    """
    문서 기반 챗봇 대화
    
    Args:
        request: 챗봇 요청
        
    Returns:
        챗봇 응답
    """
    try:
        rag_service = RAGService()
        response = await rag_service.chat(
            query=request["query"],
            context=request.get("context", [])
        )
        
        return {
            "response": response["answer"],
            "sources": response["sources"],
            "confidence": response["confidence"]
        }
        
    except Exception as e:
        logger.error(f"Chat failed: {e}")
        raise HTTPException(status_code=500, detail="챗봇 응답 중 오류가 발생했습니다.")


@router.post("/documents/upload")
async def upload_documents(files: List[dict]):
    """
    문서 업로드 및 벡터화
    
    Args:
        files: 업로드할 문서 목록
        
    Returns:
        업로드 결과
    """
    try:
        rag_service = RAGService()
        result = await rag_service.upload_documents(files)
        
        return {
            "status": "success",
            "uploaded_count": result["uploaded_count"],
            "failed_count": result["failed_count"],
            "document_ids": result["document_ids"]
        }
        
    except Exception as e:
        logger.error(f"Document upload failed: {e}")
        raise HTTPException(status_code=500, detail="문서 업로드 중 오류가 발생했습니다.")


@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """
    문서 삭제
    
    Args:
        document_id: 삭제할 문서 ID
        
    Returns:
        삭제 결과
    """
    try:
        rag_service = RAGService()
        await rag_service.delete_document(document_id)
        
        return {
            "status": "success",
            "message": f"Document {document_id} deleted successfully"
        }
        
    except Exception as e:
        logger.error(f"Document deletion failed: {e}")
        raise HTTPException(status_code=500, detail="문서 삭제 중 오류가 발생했습니다.")


