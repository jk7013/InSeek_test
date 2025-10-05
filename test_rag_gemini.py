"""
RAG 서비스와 제미나이 연동 테스트
"""

import asyncio
import os
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

async def test_rag_with_gemini():
    """RAG 서비스와 제미나이 연동 테스트"""
    try:
        # 환경 변수 설정
        os.environ["GEMINI_API_KEY"] = "AIzaSyB2Fr7GF7Hy7-hNLn-R81nprM8iDCkhU7Q"
        os.environ["GEMINI_MODEL"] = "gemini-2.0-flash"
        os.environ["GEMINI_TEMPERATURE"] = "0.7"
        os.environ["GEMINI_MAX_TOKENS"] = "4096"
        os.environ["LLM_TYPE"] = "api"
        
        from app.services.llm_service import LLMService
        
        # LLM 서비스 초기화
        llm_service = LLMService()
        
        # 모델 정보 확인
        model_info = llm_service.get_model_info()
        print(f"모델 정보: {model_info}")
        
        # 간단한 질문 테스트
        test_query = "안녕하세요! 간단한 인사말을 해주세요."
        print(f"\n질문: {test_query}")
        
        response = await llm_service.generate_response(test_query)
        print(f"응답: {response}")
        
        # 컨텍스트가 있는 질문 테스트
        context = """
        서울시는 2024년부터 시민들을 위한 새로운 복지 정책을 시행하고 있습니다.
        주요 내용은 다음과 같습니다:
        1. 기본소득 시범사업 확대
        2. 무료 급식 지원 확대
        3. 주거비 지원 강화
        """
        
        context_query = "서울시의 새로운 복지 정책에 대해 설명해주세요."
        print(f"\n컨텍스트가 있는 질문: {context_query}")
        
        response_with_context = await llm_service.generate_response(
            query=context_query,
            context=context
        )
        print(f"응답: {response_with_context}")
        
        print("\n✅ RAG 서비스와 제미나이 연동 성공!")
        
    except Exception as e:
        print(f"❌ RAG 서비스와 제미나이 연동 실패: {e}")
        print("\n문제 해결 방법:")
        print("1. 환경 변수가 올바르게 설정되어 있는지 확인")
        print("2. 모든 필요한 라이브러리가 설치되어 있는지 확인")
        print("3. API 키가 유효한지 확인")

if __name__ == "__main__":
    asyncio.run(test_rag_with_gemini())
