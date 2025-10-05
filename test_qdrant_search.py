import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http import models
import json

# 환경변수 로드
load_dotenv()

def test_qdrant_connection():
    """Qdrant 클라우드 연결 및 검색 테스트"""
    
    print("=" * 60)
    print("Qdrant 클라우드 연결 및 검색 테스트")
    print("=" * 60)
    
    # 환경변수에서 Qdrant 설정 가져오기
    qdrant_url = os.getenv("QDRANT_URL")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")
    
    if not qdrant_url or not qdrant_api_key:
        print("❌ Qdrant 환경변수가 설정되지 않았습니다.")
        print("   QDRANT_URL과 QDRANT_API_KEY를 .env 파일에 설정해주세요.")
        return
    
    print(f"Qdrant URL: {qdrant_url}")
    print(f"API Key: {qdrant_api_key[:20]}...")
    
    try:
        # Qdrant 클라이언트 생성
        client = QdrantClient(
            url=qdrant_url,
            api_key=qdrant_api_key,
        )
        
        print("\n1. Qdrant 연결 테스트")
        print("   ✅ Qdrant 클라이언트 생성 성공")
        
        # 2. 컬렉션 목록 조회
        print("\n2. 컬렉션 목록 조회")
        try:
            collections = client.get_collections()
            print(f"   ✅ {len(collections.collections)}개 컬렉션 발견")
            
            for i, collection in enumerate(collections.collections, 1):
                print(f"   {i}. {collection.name}")
                # vectors_count 속성이 없을 수 있으므로 안전하게 처리
                if hasattr(collection, 'vectors_count'):
                    print(f"      벡터 수: {collection.vectors_count}")
                if hasattr(collection, 'status'):
                    print(f"      인덱스 상태: {collection.status}")
        except Exception as e:
            print(f"   ❌ 컬렉션 목록 조회 실패: {e}")
            return
        
        # 3. 첫 번째 컬렉션에서 검색 테스트
        if collections.collections:
            collection_name = collections.collections[0].name
            print(f"\n3. 컬렉션 '{collection_name}'에서 검색 테스트")
            
            try:
                # 컬렉션 정보 먼저 조회
                collection_info = client.get_collection(collection_name)
                vector_size = collection_info.config.params.vectors.size
                print(f"   컬렉션 정보:")
                print(f"      벡터 크기: {vector_size}")
                print(f"      거리 함수: {collection_info.config.params.vectors.distance}")
                print(f"      벡터 수: {collection_info.vectors_count}")
                
                # 간단한 검색 쿼리 (모든 문서 조회)
                search_result = client.query_points(
                    collection_name=collection_name,
                    query=[0.0] * vector_size,  # 벡터 크기에 맞춤
                    limit=3
                )
                
                print(f"   ✅ {len(search_result.points)}개 결과 발견")
                
                for i, result in enumerate(search_result.points, 1):
                    print(f"\n   결과 {i}:")
                    print(f"      ID: {result.id}")
                    print(f"      점수: {result.score:.4f}")
                    print(f"      페이로드:")
                    
                    # 페이로드 출력 (JSON 형태로 예쁘게)
                    if result.payload:
                        payload_str = json.dumps(result.payload, ensure_ascii=False, indent=6)
                        print(f"      {payload_str}")
                    else:
                        print("      (페이로드 없음)")
                        
            except Exception as e:
                print(f"   ❌ 검색 실패: {e}")
        
        # 4. 키워드 기반 검색 테스트 (필터 사용)
        print(f"\n4. 키워드 기반 검색 테스트")
        try:
            # '농업' 키워드가 포함된 문서 검색
            search_result = client.query_points(
                collection_name=collection_name,
                query=[0.0] * vector_size,  # 벡터 크기에 맞춤
                query_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="keywords",
                            match=models.MatchValue(value="농업")
                        )
                    ]
                ),
                limit=2
            )
            
            print(f"   ✅ '농업' 키워드 검색: {len(search_result.points)}개 결과")
            
            for i, result in enumerate(search_result.points, 1):
                print(f"\n   결과 {i}:")
                print(f"      ID: {result.id}")
                print(f"      점수: {result.score:.4f}")
                if result.payload:
                    # 주요 필드만 출력
                    payload = result.payload
                    print(f"      도시: {payload.get('city', 'N/A')}")
                    print(f"      법령제목: {payload.get('lawTitle', 'N/A')}")
                    print(f"      조문번호: 제{payload.get('articleNumber', 'N/A')}조")
                    print(f"      조문제목: {payload.get('articleTitle', 'N/A')}")
                    print(f"      키워드: {payload.get('keywords', [])[:10]}...")  # 처음 10개만
                    
        except Exception as e:
            print(f"   ❌ 키워드 검색 실패: {e}")
            print("   (키워드 필터를 위해서는 인덱스가 필요할 수 있습니다)")
        
    except Exception as e:
        print(f"❌ Qdrant 연결 실패: {e}")
        print("   환경변수 설정을 확인해주세요.")

if __name__ == "__main__":
    test_qdrant_connection()
