"""
Qdrant 연결 테스트 스크립트
"""

import os
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

# 환경 변수 설정
os.environ["QDRANT_HOST"] = "https://e83a0016-f64f-4181-9902-f0cdebc2b964.us-east4-0.gcp.cloud.qdrant.io"
os.environ["QDRANT_API_KEY"] = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.7W0dK8wNuG4vIQr801nGr96m2zI52p4EubTYNuIgHG8"

def test_qdrant_connection():
    """Qdrant 연결 테스트"""
    try:
        print("🔍 Qdrant 연결 테스트 시작...")
        
        # Qdrant 클라이언트 초기화
        client = QdrantClient(
            url=os.environ["QDRANT_HOST"],
            api_key=os.environ["QDRANT_API_KEY"] if os.environ["QDRANT_API_KEY"] else None
        )
        
        print("✅ Qdrant 클라이언트 초기화 완료")
        
        # 컬렉션 목록 조회
        print("\n📋 컬렉션 목록:")
        collections = client.get_collections()
        for collection in collections.collections:
            print(f"  - {collection.name}")
        
        # 특정 컬렉션 정보 조회 (첫 번째 컬렉션이 있다면)
        if collections.collections:
            collection_name = collections.collections[0].name
            print(f"\n🔍 컬렉션 '{collection_name}' 정보:")
            
            collection_info = client.get_collection(collection_name)
            print(f"  - 벡터 수: {collection_info.vectors_count}")
            print(f"  - 벡터 차원: {collection_info.config.params.vectors.size}")
            print(f"  - 거리 측정: {collection_info.config.params.vectors.distance}")
            
            # 샘플 검색 테스트
            print(f"\n🔍 샘플 검색 테스트:")
            # 랜덤 벡터로 검색 테스트 (768차원 가정)
            import random
            test_vector = [random.random() for _ in range(768)]
            
            search_results = client.search(
                collection_name=collection_name,
                query_vector=test_vector,
                limit=3
            )
            
            print(f"  - 검색 결과 수: {len(search_results)}")
            for i, result in enumerate(search_results):
                print(f"    {i+1}. ID: {result.id}, Score: {result.score:.4f}")
                if result.payload:
                    print(f"       Payload: {list(result.payload.keys())}")
        
        print("\n🎉 Qdrant 연결 테스트 완료!")
        
    except Exception as e:
        print(f"❌ Qdrant 연결 실패: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_qdrant_connection()