"""
제미나이 API로 자기소개 테스트
"""

import asyncio
import os
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

async def test_gemini_intro():
    """제미나이 API 자기소개 테스트"""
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
        
        # 자기소개 요청
        intro_query = "자기소개 해줘"
        print(f"질문: {intro_query}")
        print("=" * 50)
        
        response = await llm_service.generate_response(intro_query)
        print(f"응답:\n{response}")
        print("=" * 50)
        
        print("\n✅ 제미나이 자기소개 테스트 성공!")
        
    except Exception as e:
        print(f"❌ 제미나이 자기소개 테스트 실패: {e}")

if __name__ == "__main__":
    asyncio.run(test_gemini_intro())
