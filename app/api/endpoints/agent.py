"""
Agent API 엔드포인트
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from loguru import logger

from app.services.agent_service import AgentService

router = APIRouter()


class NotificationRequestDTO(BaseModel):
    """알림 요청 모델"""
    user_id: str
    notification_type: str
    message: str


class ProjectRequestDTO(BaseModel):
    """프로젝트 요청 모델"""
    project_id: str
    task_description: str
    priority: Optional[str] = "medium"


@router.post("/notifications/send")
async def send_notification(request: NotificationRequestDTO):
    """
    개인화된 알림 전송
    
    Args:
        request: 알림 요청
        
    Returns:
        알림 전송 결과
    """
    try:
        agent_service = AgentService()
        result = await agent_service.send_notification(
            user_id=request.user_id,
            notification_type=request.notification_type,
            message=request.message
        )
        
        return {
            "status": "success",
            "notification_id": result["notification_id"],
            "sent_at": result["sent_at"]
        }
        
    except Exception as e:
        logger.error(f"Notification failed: {e}")
        raise HTTPException(status_code=500, detail="알림 전송 중 오류가 발생했습니다.")


@router.get("/notifications/schedule")
async def schedule_notifications():
    """
    시즌별 알림 스케줄링
    
    Returns:
        스케줄링 결과
    """
    try:
        agent_service = AgentService()
        result = await agent_service.schedule_notifications()
        
        return {
            "status": "success",
            "scheduled_count": result["scheduled_count"],
            "notifications": result["notifications"]
        }
        
    except Exception as e:
        logger.error(f"Notification scheduling failed: {e}")
        raise HTTPException(status_code=500, detail="알림 스케줄링 중 오류가 발생했습니다.")


@router.post("/projects/assist")
async def assist_project(request: ProjectRequestDTO):
    """
    프로젝트 진행 지원
    
    Args:
        request: 프로젝트 지원 요청
        
    Returns:
        지원 결과
    """
    try:
        agent_service = AgentService()
        result = await agent_service.assist_project(
            project_id=request.project_id,
            task_description=request.task_description,
            priority=request.priority
        )
        
        return {
            "status": "success",
            "assistance_id": result["assistance_id"],
            "recommendations": result["recommendations"],
            "estimated_time": result["estimated_time"]
        }
        
    except Exception as e:
        logger.error(f"Project assistance failed: {e}")
        raise HTTPException(status_code=500, detail="프로젝트 지원 중 오류가 발생했습니다.")


@router.get("/projects/{project_id}/status")
async def get_project_status(project_id: str):
    """
    프로젝트 상태 조회
    
    Args:
        project_id: 프로젝트 ID
        
    Returns:
        프로젝트 상태 정보
    """
    try:
        agent_service = AgentService()
        status = await agent_service.get_project_status(project_id)
        
        return {
            "project_id": project_id,
            "status": status["status"],
            "progress": status["progress"],
            "last_updated": status["last_updated"]
        }
        
    except Exception as e:
        logger.error(f"Failed to get project status: {e}")
        raise HTTPException(status_code=500, detail="프로젝트 상태 조회 중 오류가 발생했습니다.")


@router.post("/tasks/optimize")
async def optimize_tasks():
    """
    작업 최적화 수행
    
    Returns:
        최적화 결과
    """
    try:
        agent_service = AgentService()
        result = await agent_service.optimize_tasks()
        
        return {
            "status": "success",
            "optimized_count": result["optimized_count"],
            "saved_time": result["saved_time"],
            "recommendations": result["recommendations"]
        }
        
    except Exception as e:
        logger.error(f"Task optimization failed: {e}")
        raise HTTPException(status_code=500, detail="작업 최적화 중 오류가 발생했습니다.")


@router.get("/analytics/daily")
async def get_daily_analytics():
    """
    일일 분석 데이터 조회
    
    Returns:
        일일 분석 결과
    """
    try:
        agent_service = AgentService()
        analytics = await agent_service.get_daily_analytics()
        
        return {
            "date": analytics["date"],
            "total_tasks": analytics["total_tasks"],
            "completed_tasks": analytics["completed_tasks"],
            "efficiency_score": analytics["efficiency_score"],
            "insights": analytics["insights"]
        }
        
    except Exception as e:
        logger.error(f"Failed to get daily analytics: {e}")
        raise HTTPException(status_code=500, detail="일일 분석 데이터 조회 중 오류가 발생했습니다.")


