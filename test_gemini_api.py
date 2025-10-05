"""
제미나이 API 테스트 스크립트
"""

import asyncio
import os
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

async def test_gemini_api():
    """제미나이 API 테스트"""
    try:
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
        
        print("\n✅ 제미나이 API 테스트 성공!")
        
    except Exception as e:
        print(f"❌ 제미나이 API 테스트 실패: {e}")
        print("\n문제 해결 방법:")
        print("1. .env 파일에 GEMINI_API_KEY가 설정되어 있는지 확인")
        print("2. google-generativeai 라이브러리가 설치되어 있는지 확인")
        print("3. API 키가 유효한지 확인")

if __name__ == "__main__":
    asyncio.run(test_gemini_api())
