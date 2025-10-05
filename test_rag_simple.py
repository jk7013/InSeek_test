"""
간단한 RAG 테스트 스크립트
"""

import asyncio
import os
from app.services.rag_service import RAGService

async def test_rag():
    """RAG 서비스 테스트"""
    try:
        print("🔍 RAG 서비스 초기화 중...")
        rag_service = RAGService()
        print("✅ RAG 서비스 초기화 완료")
        
        print("\n📋 카테고리 목록:")
        categories = await rag_service.get_categories()
        for category in categories:
            print(f"  - {category}")
        
        print("\n🏛️ 지자체 목록:")
        governments = await rag_service.get_governments()
        for government in governments:
            print(f"  - {government}")
        
        print("\n🔍 검색 테스트:")
        search_result = await rag_service.search(
            query="세금 관련 조례",
            limit=5
        )
        print(f"검색 결과: {search_result['total_count']}개 문서")
        
        print("\n💬 챗봇 테스트:")
        chat_result = await rag_service.chat(
            query="세금 관련 조례에 대해 알려주세요"
        )
        print(f"답변: {chat_result['answer'][:100]}...")
        print(f"소스: {chat_result['sources']}")
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # 환경 변수 설정
    os.environ["GEMINI_API_KEY"] = "AIzaSyB2Fr7GF7Hy7-hNLn-R81nprM8iDCkhU7Q"
    os.environ["GEMINI_MODEL"] = "gemini-2.0-flash"
    os.environ["GEMINI_TEMPERATURE"] = "0.7"
    os.environ["GEMINI_MAX_TOKENS"] = "4096"
    os.environ["LLM_TYPE"] = "api"
    os.environ["EMBEDDING_DEVICE"] = "cpu"
    os.environ["EMBEDDING_MODEL"] = "BAAI/bge-m3"
    
    asyncio.run(test_rag())
