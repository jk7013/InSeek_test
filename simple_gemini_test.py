"""
간단한 제미나이 API 테스트
"""

import os
import asyncio
import google.generativeai as genai

async def test_gemini_direct():
    """제미나이 API 직접 테스트"""
    try:
        # API 키 설정
        api_key = "AIzaSyB2Fr7GF7Hy7-hNLn-R81nprM8iDCkhU7Q"
        genai.configure(api_key=api_key)
        
        # 사용 가능한 모델 확인
        print("사용 가능한 모델 목록:")
        for model in genai.list_models():
            if 'generateContent' in model.supported_generation_methods:
                print(f"- {model.name}")
        
        # 모델 초기화 (gemini-2.0-flash 사용)
        model = genai.GenerativeModel('gemini-2.0-flash')
        
        print("\n✅ 제미나이 API 연결 성공!")
        print(f"모델: gemini-2.0-flash")
        
        # 간단한 질문 테스트
        test_query = "안녕하세요! 간단한 인사말을 해주세요."
        print(f"\n질문: {test_query}")
        
        response = model.generate_content(test_query)
        print(f"응답: {response.text}")
        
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
        
        prompt = f"""다음 컨텍스트를 참고하여 질문에 답변해주세요:

컨텍스트:
{context}

질문: {context_query}

답변:"""
        
        response_with_context = model.generate_content(prompt)
        print(f"응답: {response_with_context.text}")
        
        print("\n🎉 제미나이 API 테스트 완전 성공!")
        
    except Exception as e:
        print(f"❌ 제미나이 API 테스트 실패: {e}")
        print("\n문제 해결 방법:")
        print("1. API 키가 유효한지 확인")
        print("2. 인터넷 연결 확인")
        print("3. google-generativeai 라이브러리 설치 확인")

if __name__ == "__main__":
    asyncio.run(test_gemini_direct())
