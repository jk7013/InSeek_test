"""
Confluence 스트리밍 첨부파일 처리 API 엔드포인트
다운로드 없이 메모리에서 직접 처리합니다.
"""

import logging
from typing import List, Dict, Optional
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel

from ...services.confluence_streaming_service import ConfluenceStreamingService
from ...core.config import get_settings

logger = logging.getLogger(__name__)

router = APIRouter()

# Pydantic 모델들
class AttachmentStreamingRequest(BaseModel):
    page_id: str
    page_title: Optional[str] = ""

class SpaceStreamingRequest(BaseModel):
    space_key: str
    page_limit: Optional[int] = 50

class AttachmentStreamingResponse(BaseModel):
    success: bool
    message: str
    processed_files: List[Dict]
    total_files: int
    processing_method: str = "streaming"

class SpaceStreamingResponse(BaseModel):
    success: bool
    message: str
    space_key: str
    total_pages: int
    total_files: int
    processing_method: str = "streaming"
    result_file: Optional[str] = None

# 의존성 주입
def get_confluence_streaming_service() -> ConfluenceStreamingService:
    """Confluence 스트리밍 서비스 의존성 주입"""
    settings = get_settings()
    
    if not all([settings.CONFLUENCE_BASE_URL, settings.CONFLUENCE_USERNAME, settings.CONFLUENCE_API_TOKEN]):
        raise HTTPException(
            status_code=500, 
            detail="Confluence 설정이 완료되지 않았습니다. 환경변수를 확인해주세요."
        )
    
    return ConfluenceStreamingService(
        base_url=settings.CONFLUENCE_BASE_URL,
        username=settings.CONFLUENCE_USERNAME,
        api_token=settings.CONFLUENCE_API_TOKEN
    )

@router.get("/pages/{page_id}/attachments")
async def get_page_attachments(
    page_id: str,
    service: ConfluenceStreamingService = Depends(get_confluence_streaming_service)
):
    """페이지의 첨부파일 목록 조회"""
    try:
        attachments = await service.get_page_attachments(page_id)
        
        return {
            "success": True,
            "page_id": page_id,
            "attachments": attachments,
            "total_count": len(attachments),
            "processing_method": "streaming"
        }
        
    except Exception as e:
        logger.error(f"첨부파일 목록 조회 실패: {e}")
        raise HTTPException(status_code=500, detail=f"첨부파일 목록 조회 실패: {str(e)}")

@router.post("/pages/process-attachments", response_model=AttachmentStreamingResponse)
async def process_page_attachments_streaming(
    request: AttachmentStreamingRequest,
    background_tasks: BackgroundTasks,
    service: ConfluenceStreamingService = Depends(get_confluence_streaming_service)
):
    """페이지의 첨부파일 스트리밍 처리 (다운로드 없이 메모리에서 직접 처리)"""
    try:
        processed_files = await service.process_page_attachments_streaming(
            page_id=request.page_id,
            page_title=request.page_title or ""
        )
        
        return AttachmentStreamingResponse(
            success=True,
            message=f"페이지의 {len(processed_files)}개 첨부파일이 스트리밍으로 처리되었습니다.",
            processed_files=processed_files,
            total_files=len(processed_files),
            processing_method="streaming"
        )
        
    except Exception as e:
        logger.error(f"페이지 첨부파일 스트리밍 처리 실패: {e}")
        raise HTTPException(status_code=500, detail=f"첨부파일 스트리밍 처리 실패: {str(e)}")

@router.post("/spaces/process-attachments", response_model=SpaceStreamingResponse)
async def process_space_attachments_streaming(
    request: SpaceStreamingRequest,
    background_tasks: BackgroundTasks,
    service: ConfluenceStreamingService = Depends(get_confluence_streaming_service)
):
    """스페이스의 모든 첨부파일 스트리밍 일괄 처리"""
    try:
        result = await service.batch_process_space_attachments_streaming(
            space_key=request.space_key,
            page_limit=request.page_limit
        )
        
        return SpaceStreamingResponse(
            success=True,
            message=f"스페이스 '{request.space_key}'의 {result['total_pages']}개 페이지에서 {result['total_files']}개 파일이 스트리밍으로 처리되었습니다.",
            space_key=request.space_key,
            total_pages=result['total_pages'],
            total_files=result['total_files'],
            processing_method="streaming",
            result_file=f"{request.space_key}_streaming_attachments.json"
        )
        
    except Exception as e:
        logger.error(f"스페이스 첨부파일 스트리밍 처리 실패: {e}")
        raise HTTPException(status_code=500, detail=f"스페이스 첨부파일 스트리밍 처리 실패: {str(e)}")

@router.get("/spaces/{space_key}/pages")
async def get_space_pages(
    space_key: str,
    limit: int = 50,
    service: ConfluenceStreamingService = Depends(get_confluence_streaming_service)
):
    """스페이스의 페이지 목록 조회"""
    try:
        pages = await service._get_space_pages(space_key, limit)
        
        return {
            "success": True,
            "space_key": space_key,
            "pages": pages,
            "total_count": len(pages),
            "processing_method": "streaming"
        }
        
    except Exception as e:
        logger.error(f"스페이스 페이지 목록 조회 실패: {e}")
        raise HTTPException(status_code=500, detail=f"스페이스 페이지 목록 조회 실패: {str(e)}")

@router.get("/health")
async def health_check():
    """서비스 상태 확인"""
    return {
        "success": True,
        "message": "Confluence 스트리밍 첨부파일 서비스가 정상적으로 동작 중입니다.",
        "service": "confluence-streaming",
        "processing_method": "streaming"
    }

@router.get("/comparison")
async def processing_method_comparison():
    """처리 방식 비교 정보"""
    return {
        "streaming_method": {
            "name": "스트리밍 처리",
            "description": "다운로드 없이 메모리에서 직접 처리",
            "advantages": [
                "디스크 공간 절약",
                "빠른 처리 속도",
                "보안성 향상",
                "확장성 우수"
            ],
            "disadvantages": [
                "메모리 사용량 증가",
                "대용량 파일 처리 제한"
            ]
        },
        "download_method": {
            "name": "다운로드 처리",
            "description": "파일을 로컬에 다운로드 후 처리",
            "advantages": [
                "메모리 사용량 적음",
                "대용량 파일 처리 가능",
                "파일 재사용 가능"
            ],
            "disadvantages": [
                "디스크 공간 필요",
                "I/O 오버헤드",
                "보안 위험",
                "확장성 제한"
            ]
        }
    }




