"""
통합 워크플로우 API 엔드포인트
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from loguru import logger

from app.services.workflow_service import WorkflowService

router = APIRouter()


class WorkflowRequestDTO(BaseModel):
    """워크플로우 요청 모델"""
    user_id: str
    task_type: str
    description: str
    priority: Optional[str] = "medium"


class DailyReportRequestDTO(BaseModel):
    """일일보고 요청 모델"""
    user_id: str
    report_date: str
    content: str


@router.post("/integrate")
async def integrate_workflow(request: WorkflowRequestDTO):
    """
    RAG + Agent 통합 워크플로우 실행
    
    Args:
        request: 워크플로우 요청
        
    Returns:
        통합 워크플로우 결과
    """
    try:
        workflow_service = WorkflowService()
        result = await workflow_service.integrate_workflow(
            user_id=request.user_id,
            task_type=request.task_type,
            description=request.description,
            priority=request.priority
        )
        
        return {
            "workflow_id": result["workflow_id"],
            "rag_results": result["rag_results"],
            "agent_recommendations": result["agent_recommendations"],
            "integrated_solution": result["integrated_solution"]
        }
        
    except Exception as e:
        logger.error(f"Workflow integration failed: {e}")
        raise HTTPException(status_code=500, detail="워크플로우 통합 중 오류가 발생했습니다.")


@router.post("/daily-report/analyze")
async def analyze_daily_report(request: DailyReportRequestDTO):
    """
    일일보고 분석 및 리소스 추천
    
    Args:
        request: 일일보고 요청
        
    Returns:
        분석 결과 및 추천
    """
    try:
        workflow_service = WorkflowService()
        result = await workflow_service.analyze_daily_report(
            user_id=request.user_id,
            report_date=request.report_date,
            content=request.content
        )
        
        return {
            "analysis": result["analysis"],
            "recommendations": result["recommendations"],
            "resources": result["resources"],
            "priority_tasks": result["priority_tasks"]
        }
        
    except Exception as e:
        logger.error(f"Daily report analysis failed: {e}")
        raise HTTPException(status_code=500, detail="일일보고 분석 중 오류가 발생했습니다.")


@router.get("/resources/recommend")
async def recommend_resources(user_id: str, task_type: str):
    """
    맞춤형 리소스 추천
    
    Args:
        user_id: 사용자 ID
        task_type: 작업 유형
        
    Returns:
        추천 리소스 목록
    """
    try:
        workflow_service = WorkflowService()
        resources = await workflow_service.recommend_resources(user_id, task_type)
        
        return {
            "user_id": user_id,
            "task_type": task_type,
            "resources": resources
        }
        
    except Exception as e:
        logger.error(f"Resource recommendation failed: {e}")
        raise HTTPException(status_code=500, detail="리소스 추천 중 오류가 발생했습니다.")


@router.get("/status/{workflow_id}")
async def get_workflow_status(workflow_id: str):
    """
    워크플로우 상태 조회
    
    Args:
        workflow_id: 워크플로우 ID
        
    Returns:
        워크플로우 상태
    """
    try:
        workflow_service = WorkflowService()
        status = await workflow_service.get_workflow_status(workflow_id)
        
        return {
            "workflow_id": workflow_id,
            "status": status["status"],
            "progress": status["progress"],
            "current_step": status["current_step"],
            "estimated_completion": status["estimated_completion"]
        }
        
    except Exception as e:
        logger.error(f"Failed to get workflow status: {e}")
        raise HTTPException(status_code=500, detail="워크플로우 상태 조회 중 오류가 발생했습니다.")


@router.post("/pause/{workflow_id}")
async def pause_workflow(workflow_id: str):
    """
    워크플로우 일시정지
    
    Args:
        workflow_id: 워크플로우 ID
        
    Returns:
        일시정지 결과
    """
    try:
        workflow_service = WorkflowService()
        result = await workflow_service.pause_workflow(workflow_id)
        
        return {
            "workflow_id": workflow_id,
            "status": "paused",
            "paused_at": result["paused_at"]
        }
        
    except Exception as e:
        logger.error(f"Failed to pause workflow: {e}")
        raise HTTPException(status_code=500, detail="워크플로우 일시정지 중 오류가 발생했습니다.")


@router.post("/resume/{workflow_id}")
async def resume_workflow(workflow_id: str):
    """
    워크플로우 재개
    
    Args:
        workflow_id: 워크플로우 ID
        
    Returns:
        재개 결과
    """
    try:
        workflow_service = WorkflowService()
        result = await workflow_service.resume_workflow(workflow_id)
        
        return {
            "workflow_id": workflow_id,
            "status": "resumed",
            "resumed_at": result["resumed_at"]
        }
        
    except Exception as e:
        logger.error(f"Failed to resume workflow: {e}")
        raise HTTPException(status_code=500, detail="워크플로우 재개 중 오류가 발생했습니다.")


@router.delete("/cancel/{workflow_id}")
async def cancel_workflow(workflow_id: str):
    """
    워크플로우 취소
    
    Args:
        workflow_id: 워크플로우 ID
        
    Returns:
        취소 결과
    """
    try:
        workflow_service = WorkflowService()
        await workflow_service.cancel_workflow(workflow_id)
        
        return {
            "workflow_id": workflow_id,
            "status": "cancelled",
            "cancelled_at": "now"
        }
        
    except Exception as e:
        logger.error(f"Failed to cancel workflow: {e}")
        raise HTTPException(status_code=500, detail="워크플로우 취소 중 오류가 발생했습니다.")


@router.get("/history/{user_id}")
async def get_workflow_history(user_id: str, limit: int = 10):
    """
    사용자 워크플로우 히스토리 조회
    
    Args:
        user_id: 사용자 ID
        limit: 조회할 개수
        
    Returns:
        워크플로우 히스토리
    """
    try:
        workflow_service = WorkflowService()
        history = await workflow_service.get_workflow_history(user_id, limit)
        
        return {
            "user_id": user_id,
            "workflows": history,
            "total_count": len(history)
        }
        
    except Exception as e:
        logger.error(f"Failed to get workflow history: {e}")
        raise HTTPException(status_code=500, detail="워크플로우 히스토리 조회 중 오류가 발생했습니다.")


