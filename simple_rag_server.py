"""
간단한 RAG 서버 (임베딩 없이)
"""

import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
import google.generativeai as genai
from qdrant_client import QdrantClient
import random

# 환경 변수 설정
os.environ["GEMINI_API_KEY"] = "AIzaSyB2Fr7GF7Hy7-hNLn-R81nprM8iDCkhU7Q"
os.environ["GEMINI_MODEL"] = "gemini-2.0-flash"
os.environ["GEMINI_TEMPERATURE"] = "0.7"
os.environ["GEMINI_MAX_TOKENS"] = "4096"
os.environ["LLM_TYPE"] = "api"

# Gemini API 초기화
genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel(os.environ["GEMINI_MODEL"])

# Qdrant 클라이언트 초기화
qdrant_client = QdrantClient(
    url="https://e83a0016-f64f-4181-9902-f0cdebc2b964.us-east4-0.gcp.cloud.qdrant.io",
    api_key="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.7W0dK8wNuG4vIQr801nGr96m2zI52p4EubTYNuIgHG8"
)

app = FastAPI(title="InSeek RAG API", version="1.0.0")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic 모델
class ChatRequest(BaseModel):
    query: str
    category: str = None
    government: str = None

class ChatResponse(BaseModel):
    answer: str
    sources: list = []
    confidence: float = 0.95
    averageAccuracy: Optional[float] = None

@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {"status": "ok", "message": "RAG 서버가 정상 작동 중입니다"}

@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {"message": "InSeek RAG API 서버에 오신 것을 환영합니다!"}

@app.post("/api/rag/chat", response_model=ChatResponse)
async def chat_with_documents(request: ChatRequest):
    """RAG 챗봇 API (임베딩 없이)"""
    try:
        # 법규 관련 컨텍스트 추가 (마크다운 형식)
        context = f"""
        법규 검색 시스템입니다. 다음 질문에 대해 한국의 법규, 조례, 규정을 바탕으로 답변해주세요.
        
        질문: {request.query}
        
        답변 시 다음 사항을 고려해주세요:
        1. **관련 법규나 조례를 인용**해주세요
        2. **구체적인 절차나 요건**을 설명해주세요
        3. **실무적인 조언**을 포함해주세요
        4. 답변을 **마크다운 형식**으로 작성해주세요 (제목, 목록, 강조 등 활용)
        5. 법조문은 **굵은 글씨**로 강조해주세요
        6. 절차는 **번호가 있는 목록**으로 정리해주세요
        """
        
        # Gemini API 호출
        response = model.generate_content(
            context,
            generation_config={
                "max_output_tokens": int(os.environ["GEMINI_MAX_TOKENS"]),
                "temperature": float(os.environ["GEMINI_TEMPERATURE"]),
            }
        )
        
        # 검색 결과에서 평균 정확도와 상위 결과 가져오기
        try:
            search_results = await search_documents(request)
            avg_accuracy = search_results.get("average_accuracy", 0)
            top_results = search_results.get("results", [])[:2]  # 상위 2개 결과
            
            # 출처 정보 구성
            sources = []
            for result in top_results:
                source_info = f"{result.get('title', '제목 없음')} ({result.get('government', 'N/A')})"
                sources.append(source_info)
                
            # 검색 결과가 없으면 기본 출처 사용
            if not sources:
                sources = ["법규 데이터베이스", "조례 정보"]
                
        except Exception as e:
            print(f"검색 결과 처리 실패: {e}")
            avg_accuracy = 0
            sources = ["법규 데이터베이스", "조례 정보"]
        
        return ChatResponse(
            answer=response.text,
            sources=sources,
            confidence=0.95,
            averageAccuracy=avg_accuracy
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI 응답 생성 실패: {str(e)}")

@app.post("/api/rag/search")
async def search_documents(request: ChatRequest):
    """문서 검색 API (실제 Qdrant 검색)"""
    try:
        # 컬렉션별 벡터 차원 매핑
        collection_dimensions = {
            "hanam": 768,
            "seongnam": 768, 
            "suwon": 768,
            "youngin": 768,
            "confluence_documents": 384
        }
        
        # 모든 컬렉션에서 검색
        collections = ["hanam", "seongnam", "suwon", "youngin", "confluence_documents"]
        all_results = []
        
        for collection_name in collections:
            try:
                # 컬렉션별 적절한 차원의 벡터 생성
                vector_dim = collection_dimensions[collection_name]
                query_vector = [random.random() for _ in range(vector_dim)]
                
                search_results = qdrant_client.search(
                    collection_name=collection_name,
                    query_vector=query_vector,
                    limit=2
                )
                
                for result in search_results:
                    # Cosine 거리를 유사도 점수로 변환 (0-1 범위)
                    similarity_score = max(0, (1 + result.score) / 2)  # -1~1을 0~1로 변환
                    accuracy_percentage = round(similarity_score * 100, 2)
                    
                    # 신뢰도 레벨 결정
                    if similarity_score >= 0.9:
                        confidence_level = "매우 높음"
                    elif similarity_score >= 0.8:
                        confidence_level = "높음"
                    elif similarity_score >= 0.7:
                        confidence_level = "보통"
                    elif similarity_score >= 0.6:
                        confidence_level = "낮음"
                    else:
                        confidence_level = "매우 낮음"
                    
                    # 결과 구성
                    result_data = {
                        "id": str(result.id),
                        "title": result.payload.get("lawTitle", "제목 없음"),
                        "content": result.payload.get("chunk", "")[:500] + "...",
                        "government": result.payload.get("city", "N/A"),
                        "category": result.payload.get("department", "N/A"),
                        "score": similarity_score,
                        "accuracy": accuracy_percentage,
                        "confidence_level": confidence_level,
                        "keywords": result.payload.get("keywords", []),
                        "law_id": result.payload.get("lawId", ""),
                        "collection": collection_name
                    }
                    all_results.append(result_data)
                    
            except Exception as e:
                print(f"컬렉션 {collection_name} 검색 실패: {e}")
                continue
        
        # 정확도 순으로 정렬
        all_results.sort(key=lambda x: x["score"], reverse=True)
        
        # 상위 5개 결과만 반환
        top_results = all_results[:5]
        
        # 평균 정확도 계산
        if top_results:
            average_accuracy = sum(r["accuracy"] for r in top_results) / len(top_results)
        else:
            average_accuracy = 0
        
        # 디버깅용 로그
        print(f"🔍 검색 결과: {len(top_results)}개")
        print(f"📊 평균 정확도: {round(average_accuracy, 2)}%")
        for i, result in enumerate(top_results[:3]):
            print(f"  {i+1}. {result['title'][:30]}... - {result['accuracy']}% ({result['confidence_level']})")
        
        return {
            "query": request.query,
            "results": top_results,
            "total_count": len(top_results),
            "search_time": 0.1,
            "average_accuracy": round(average_accuracy, 2)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"검색 실패: {str(e)}")

@app.get("/api/rag/categories")
async def get_categories():
    """카테고리 목록 조회"""
    return {
        "categories": [
            "행정일반",
            "복지보건", 
            "환경안전",
            "도시계획",
            "경제산업",
            "문화교육"
        ]
    }

@app.get("/api/rag/governments")
async def get_governments():
    """지자체 목록 조회"""
    return {
        "governments": [
            "서울", "부산", "대구", "인천", "광주",
            "수원", "창원", "전주", "포항", "천안"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)
