"""
API 라우터 정의
"""

from fastapi import APIRouter

from app.api.endpoints import rag, agent, workflow, law_workflow, data_processing, confluence_attachments, confluence_streaming

# 메인 API 라우터
api_router = APIRouter()

# 하위 라우터 등록
api_router.include_router(rag.router, prefix="/rag", tags=["RAG"])
api_router.include_router(agent.router, prefix="/agents", tags=["Agent"])
api_router.include_router(workflow.router, prefix="/workflows", tags=["Workflow"])
api_router.include_router(law_workflow.router, prefix="/law-workflows", tags=["Law Workflow"])
api_router.include_router(data_processing.router, prefix="/data-processing", tags=["Data Processing"])
api_router.include_router(confluence_attachments.router, prefix="/confluence-attachments", tags=["Confluence Attachments"])
api_router.include_router(confluence_streaming.router, prefix="/confluence-streaming", tags=["Confluence Streaming"])

