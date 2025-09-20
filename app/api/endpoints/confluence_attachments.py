"""
Confluence 첨부파일 처리 API 엔드포인트
"""

import logging
from typing import List, Dict, Optional
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel

from ...services.confluence_attachment_service import ConfluenceAttachmentService
from ...core.config import get_settings

logger = logging.getLogger(__name__)

router = APIRouter()

# Pydantic 모델들
class AttachmentProcessRequest(BaseModel):
    page_id: str
    page_title: Optional[str] = ""

class SpaceProcessRequest(BaseModel):
    space_key: str
    page_limit: Optional[int] = 50

class AttachmentProcessResponse(BaseModel):
    success: bool
    message: str
    processed_files: List[Dict]
    total_files: int

class SpaceProcessResponse(BaseModel):
    success: bool
    message: str
    space_key: str
    total_pages: int
    total_files: int
    result_file: Optional[str] = None

# 의존성 주입
def get_confluence_attachment_service() -> ConfluenceAttachmentService:
    """Confluence 첨부파일 서비스 의존성 주입"""
    settings = get_settings()
    
    if not all([settings.CONFLUENCE_BASE_URL, settings.CONFLUENCE_USERNAME, settings.CONFLUENCE_API_TOKEN]):
        raise HTTPException(
            status_code=500, 
            detail="Confluence 설정이 완료되지 않았습니다. 환경변수를 확인해주세요."
        )
    
    return ConfluenceAttachmentService(
        base_url=settings.CONFLUENCE_BASE_URL,
        username=settings.CONFLUENCE_USERNAME,
        api_token=settings.CONFLUENCE_API_TOKEN
    )

@router.get("/pages/{page_id}/attachments")
async def get_page_attachments(
    page_id: str,
    service: ConfluenceAttachmentService = Depends(get_confluence_attachment_service)
):
    """페이지의 첨부파일 목록 조회"""
    try:
        attachments = await service.get_page_attachments(page_id)
        
        return {
            "success": True,
            "page_id": page_id,
            "attachments": attachments,
            "total_count": len(attachments)
        }
        
    except Exception as e:
        logger.error(f"첨부파일 목록 조회 실패: {e}")
        raise HTTPException(status_code=500, detail=f"첨부파일 목록 조회 실패: {str(e)}")

@router.post("/pages/process-attachments", response_model=AttachmentProcessResponse)
async def process_page_attachments(
    request: AttachmentProcessRequest,
    background_tasks: BackgroundTasks,
    service: ConfluenceAttachmentService = Depends(get_confluence_attachment_service)
):
    """페이지의 첨부파일 처리 (전처리 및 청킹)"""
    try:
        processed_files = await service.process_page_attachments(
            page_id=request.page_id,
            page_title=request.page_title or ""
        )
        
        return AttachmentProcessResponse(
            success=True,
            message=f"페이지의 {len(processed_files)}개 첨부파일이 처리되었습니다.",
            processed_files=processed_files,
            total_files=len(processed_files)
        )
        
    except Exception as e:
        logger.error(f"페이지 첨부파일 처리 실패: {e}")
        raise HTTPException(status_code=500, detail=f"첨부파일 처리 실패: {str(e)}")

@router.post("/spaces/process-attachments", response_model=SpaceProcessResponse)
async def process_space_attachments(
    request: SpaceProcessRequest,
    background_tasks: BackgroundTasks,
    service: ConfluenceAttachmentService = Depends(get_confluence_attachment_service)
):
    """스페이스의 모든 첨부파일 일괄 처리"""
    try:
        result = await service.batch_process_space_attachments(
            space_key=request.space_key,
            page_limit=request.page_limit
        )
        
        return SpaceProcessResponse(
            success=True,
            message=f"스페이스 '{request.space_key}'의 {result['total_pages']}개 페이지에서 {result['total_files']}개 파일이 처리되었습니다.",
            space_key=request.space_key,
            total_pages=result['total_pages'],
            total_files=result['total_files'],
            result_file=f"{request.space_key}_processed_attachments.json"
        )
        
    except Exception as e:
        logger.error(f"스페이스 첨부파일 처리 실패: {e}")
        raise HTTPException(status_code=500, detail=f"스페이스 첨부파일 처리 실패: {str(e)}")

@router.get("/spaces/{space_key}/pages")
async def get_space_pages(
    space_key: str,
    limit: int = 50,
    service: ConfluenceAttachmentService = Depends(get_confluence_attachment_service)
):
    """스페이스의 페이지 목록 조회"""
    try:
        pages = await service._get_space_pages(space_key, limit)
        
        return {
            "success": True,
            "space_key": space_key,
            "pages": pages,
            "total_count": len(pages)
        }
        
    except Exception as e:
        logger.error(f"스페이스 페이지 목록 조회 실패: {e}")
        raise HTTPException(status_code=500, detail=f"스페이스 페이지 목록 조회 실패: {str(e)}")

@router.get("/processing-history")
async def get_processing_history(
    service: ConfluenceAttachmentService = Depends(get_confluence_attachment_service)
):
    """처리 히스토리 조회"""
    try:
        history = await service.get_processing_history()
        
        return {
            "success": True,
            "history": history,
            "total_count": len(history)
        }
        
    except Exception as e:
        logger.error(f"처리 히스토리 조회 실패: {e}")
        raise HTTPException(status_code=500, detail=f"처리 히스토리 조회 실패: {str(e)}")

@router.get("/downloads/{filename}")
async def download_processed_file(
    filename: str,
    service: ConfluenceAttachmentService = Depends(get_confluence_attachment_service)
):
    """처리된 파일 다운로드"""
    try:
        from fastapi.responses import FileResponse
        
        file_path = service.download_dir / filename
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="파일을 찾을 수 없습니다.")
        
        return FileResponse(
            path=str(file_path),
            filename=filename,
            media_type='application/json'
        )
        
    except Exception as e:
        logger.error(f"파일 다운로드 실패: {e}")
        raise HTTPException(status_code=500, detail=f"파일 다운로드 실패: {str(e)}")

@router.get("/health")
async def health_check():
    """서비스 상태 확인"""
    return {
        "success": True,
        "message": "Confluence 첨부파일 서비스가 정상적으로 동작 중입니다.",
        "service": "confluence-attachments"
    }




