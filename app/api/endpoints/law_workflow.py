"""
법령 워크플로우 API 엔드포인트
국가법령센터 데이터 수집부터 Confluence 업로드까지의 워크플로우를 관리합니다.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from pydantic import BaseModel
from typing import List, Dict, Optional
import logging

from app.services.law_workflow_service import LawWorkflowService
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

# Pydantic 모델
class WorkflowRequestDTO(BaseModel):
    keywords: List[str]
    space_key: str
    max_per_keyword: int = 10

class WorkflowResponseDTO(BaseModel):
    workflow_id: str
    status: str
    message: str

class WorkflowStatusResponseDTO(BaseModel):
    workflow_id: str
    status: str
    start_time: str
    end_time: Optional[str]
    steps: List[Dict]
    summary: Optional[Dict]

# 워크플로우 서비스 인스턴스
def get_workflow_service():
    return LawWorkflowService(
        confluence_base_url=settings.CONFLUENCE_BASE_URL,
        confluence_username=settings.CONFLUENCE_USERNAME,
        confluence_api_token=settings.CONFLUENCE_API_TOKEN
    )

@router.post("/workflow/start", response_model=WorkflowResponseDTO)
async def start_law_workflow(
    request: WorkflowRequestDTO,
    background_tasks: BackgroundTasks,
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """법령 워크플로우 시작"""
    try:
        # 백그라운드에서 워크플로우 실행
        background_tasks.add_task(
            workflow_service.execute_full_workflow,
            request.keywords,
            request.space_key,
            request.max_per_keyword
        )
        
        return WorkflowResponseDTO(
            workflow_id="background_task",
            status="started",
            message=f"워크플로우가 백그라운드에서 시작되었습니다. 키워드: {', '.join(request.keywords)}"
        )
        
    except Exception as e:
        logger.error(f"워크플로우 시작 실패: {e}")
        raise HTTPException(status_code=500, detail=f"워크플로우 시작 실패: {str(e)}")

@router.post("/workflow/execute", response_model=Dict)
async def execute_law_workflow(
    request: WorkflowRequestDTO,
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """법령 워크플로우 동기 실행 (테스트용)"""
    try:
        result = await workflow_service.execute_full_workflow(
            request.keywords,
            request.space_key,
            request.max_per_keyword
        )
        
        return {
            "workflow_id": result.get("workflow_id"),
            "status": result.get("status"),
            "message": "워크플로우가 완료되었습니다.",
            "result": result
        }
        
    except Exception as e:
        logger.error(f"워크플로우 실행 실패: {e}")
        raise HTTPException(status_code=500, detail=f"워크플로우 실행 실패: {str(e)}")

@router.get("/workflow/{workflow_id}/status", response_model=WorkflowStatusResponseDTO)
async def get_workflow_status(
    workflow_id: str,
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """워크플로우 상태 조회"""
    try:
        status = await workflow_service.get_workflow_status(workflow_id)
        return WorkflowStatusResponseDTO(**status)
        
    except Exception as e:
        logger.error(f"워크플로우 상태 조회 실패: {e}")
        raise HTTPException(status_code=500, detail=f"워크플로우 상태 조회 실패: {str(e)}")

@router.get("/workflow/list")
async def get_all_workflows(
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """모든 워크플로우 목록 조회"""
    try:
        workflows = await workflow_service.get_all_workflows()
        return {"workflows": workflows}
        
    except Exception as e:
        logger.error(f"워크플로우 목록 조회 실패: {e}")
        raise HTTPException(status_code=500, detail=f"워크플로우 목록 조회 실패: {str(e)}")

@router.post("/workflow/{workflow_id}/retry")
async def retry_workflow(
    workflow_id: str,
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """워크플로우 재시도"""
    try:
        result = await workflow_service.retry_workflow(workflow_id)
        return {
            "workflow_id": workflow_id,
            "status": "retrying",
            "message": "워크플로우가 재시도되었습니다."
        }
        
    except Exception as e:
        logger.error(f"워크플로우 재시도 실패: {e}")
        raise HTTPException(status_code=500, detail=f"워크플로우 재시도 실패: {str(e)}")

@router.get("/downloaded-files")
async def get_downloaded_files(
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """다운로드된 파일 목록 조회"""
    try:
        files = await workflow_service.get_downloaded_files()
        return {"files": files}
        
    except Exception as e:
        logger.error(f"다운로드된 파일 목록 조회 실패: {e}")
        raise HTTPException(status_code=500, detail=f"다운로드된 파일 목록 조회 실패: {str(e)}")

@router.get("/confluence/upload-history")
async def get_upload_history(
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """Confluence 업로드 히스토리 조회"""
    try:
        history = await workflow_service.get_upload_history()
        return {"upload_history": history}
        
    except Exception as e:
        logger.error(f"업로드 히스토리 조회 실패: {e}")
        raise HTTPException(status_code=500, detail=f"업로드 히스토리 조회 실패: {str(e)}")

@router.delete("/cleanup-files")
async def cleanup_files(
    days: int = 30,
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """오래된 파일 정리"""
    try:
        result = await workflow_service.cleanup_files(days)
        return {
            "message": f"{days}일 이상 된 파일이 정리되었습니다.",
            "deleted_count": result.get("deleted_count", 0)
        }
        
    except Exception as e:
        logger.error(f"파일 정리 실패: {e}")
        raise HTTPException(status_code=500, detail=f"파일 정리 실패: {str(e)}")

@router.get("/confluence/spaces")
async def get_confluence_spaces(
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """Confluence 스페이스 목록 조회"""
    try:
        spaces = await workflow_service.get_confluence_spaces()
        return {"spaces": spaces}
        
    except Exception as e:
        logger.error(f"Confluence 스페이스 목록 조회 실패: {e}")
        raise HTTPException(status_code=500, detail=f"Confluence 스페이스 목록 조회 실패: {str(e)}")

@router.get("/confluence/pages/{space_key}")
async def get_confluence_pages(
    space_key: str,
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """Confluence 스페이스의 페이지 목록 조회"""
    try:
        pages = await workflow_service.get_confluence_pages(space_key)
        return {
            "space_key": space_key,
            "pages": pages
        }
        
    except Exception as e:
        logger.error(f"Confluence 페이지 목록 조회 실패: {e}")
        raise HTTPException(status_code=500, detail=f"Confluence 페이지 목록 조회 실패: {str(e)}")

@router.post("/confluence/create-page")
async def create_confluence_page(
    request: dict,
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """Confluence 페이지 생성"""
    try:
        result = await workflow_service.create_confluence_page(
            space_key=request["space_key"],
            title=request["title"],
            content=request["content"],
            parent_id=request.get("parent_id")
        )
        
        return {
            "message": "페이지가 생성되었습니다.",
            "page_id": result.get("page_id"),
            "url": result.get("url")
        }
        
    except Exception as e:
        logger.error(f"Confluence 페이지 생성 실패: {e}")
        raise HTTPException(status_code=500, detail=f"Confluence 페이지 생성 실패: {str(e)}")

@router.put("/confluence/update-page/{page_id}")
async def update_confluence_page(
    page_id: str,
    request: dict,
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """Confluence 페이지 업데이트"""
    try:
        result = await workflow_service.update_confluence_page(
            page_id=page_id,
            title=request.get("title"),
            content=request.get("content")
        )
        
        return {
            "message": "페이지가 업데이트되었습니다.",
            "page_id": page_id,
            "version": result.get("version")
        }
        
    except Exception as e:
        logger.error(f"Confluence 페이지 업데이트 실패: {e}")
        raise HTTPException(status_code=500, detail=f"Confluence 페이지 업데이트 실패: {str(e)}")

@router.delete("/confluence/delete-page/{page_id}")
async def delete_confluence_page(
    page_id: str,
    workflow_service: LawWorkflowService = Depends(get_workflow_service)
):
    """Confluence 페이지 삭제"""
    try:
        await workflow_service.delete_confluence_page(page_id)
        
        return {
            "message": "페이지가 삭제되었습니다.",
            "page_id": page_id
        }
        
    except Exception as e:
        logger.error(f"Confluence 페이지 삭제 실패: {e}")
        raise HTTPException(status_code=500, detail=f"Confluence 페이지 삭제 실패: {str(e)}")

