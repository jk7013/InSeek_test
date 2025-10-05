"""
간단한 테스트 서버
"""

import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import google.generativeai as genai
from app.services.rag_service import RAGService

# 환경 변수 설정
os.environ["GEMINI_API_KEY"] = "AIzaSyB2Fr7GF7Hy7-hNLn-R81nprM8iDCkhU7Q"
os.environ["GEMINI_MODEL"] = "gemini-2.0-flash"
os.environ["GEMINI_TEMPERATURE"] = "0.7"
os.environ["GEMINI_MAX_TOKENS"] = "4096"
os.environ["LLM_TYPE"] = "api"

# Gemini API 초기화
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel(os.environ["GEMINI_MODEL"])

# RAG 서비스 초기화
rag_service = RAGService()

app = FastAPI(title="InSeek API", version="1.0.0")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {"status": "ok", "message": "서버가 정상 작동 중입니다"}

@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {"message": "InSeek API 서버에 오신 것을 환영합니다!"}

# Pydantic 모델
class ChatRequest(BaseModel):
    query: str
    category: str = None
    government: str = None

class ChatResponse(BaseModel):
    answer: str
    sources: list = []
    confidence: float = 0.95

@app.post("/api/rag/chat", response_model=ChatResponse)
async def chat_with_documents(request: ChatRequest):
    """RAG 챗봇 API"""
    try:
        # RAG 서비스를 통한 검색 및 답변 생성
        rag_result = await rag_service.chat(
            query=request.query,
            category=request.category,
            government=request.government
        )
        
        return ChatResponse(
            answer=rag_result["answer"],
            sources=rag_result["sources"],
            confidence=rag_result["confidence"]
        )
        
    except Exception as e:
        # RAG 실패 시 기본 Gemini 응답으로 폴백
        try:
            response = model.generate_content(
                request.query,
                generation_config={
                    "max_output_tokens": int(os.environ["GEMINI_MAX_TOKENS"]),
                    "temperature": float(os.environ["GEMINI_TEMPERATURE"]),
                }
            )
            
            return ChatResponse(
                answer=response.text,
                sources=["일반 AI 응답"],
                confidence=0.8
            )
        except Exception as fallback_error:
            raise HTTPException(status_code=500, detail=f"AI 응답 생성 실패: {str(fallback_error)}")

@app.post("/api/rag/search")
async def search_documents(request: ChatRequest):
    """문서 검색 API"""
    try:
        search_result = await rag_service.search(
            query=request.query,
            category=request.category,
            government=request.government,
            limit=10
        )
        
        return {
            "query": request.query,
            "results": search_result["documents"],
            "total_count": search_result["total_count"],
            "search_time": search_result["search_time"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"검색 실패: {str(e)}")

@app.get("/api/rag/categories")
async def get_categories():
    """카테고리 목록 조회"""
    try:
        categories = await rag_service.get_categories()
        return {"categories": categories}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"카테고리 조회 실패: {str(e)}")

@app.get("/api/rag/governments")
async def get_governments():
    """지자체 목록 조회"""
    try:
        governments = await rag_service.get_governments()
        return {"governments": governments}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"지자체 조회 실패: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
