import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http import models
import json

# 환경변수 로드
load_dotenv()

def test_simple_qdrant_search():
    """간단한 Qdrant 검색 테스트"""
    
    print("=" * 60)
    print("간단한 Qdrant 검색 테스트")
    print("=" * 60)
    
    # 환경변수에서 Qdrant 설정 가져오기
    qdrant_url = os.getenv("QDRANT_URL")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")
    
    try:
        # Qdrant 클라이언트 생성
        client = QdrantClient(
            url=qdrant_url,
            api_key=qdrant_api_key,
        )
        
        collection_name = "confluence_documents"
        
        # 1. 컬렉션 정보 조회
        print("1. 컬렉션 정보 조회")
        collection_info = client.get_collection(collection_name)
        print(f"   벡터 크기: {collection_info.config.params.vectors.size}")
        print(f"   거리 함수: {collection_info.config.params.vectors.distance}")
        print(f"   벡터 수: {collection_info.vectors_count}")
        
        # 2. 스크롤로 모든 데이터 조회 (작은 샘플)
        print("\n2. 데이터 스크롤 조회")
        try:
            scroll_result = client.scroll(
                collection_name=collection_name,
                limit=5,
                with_payload=True,
                with_vectors=False
            )
            
            print(f"   ✅ {len(scroll_result[0])}개 문서 발견")
            
            for i, point in enumerate(scroll_result[0], 1):
                print(f"\n   문서 {i}:")
                print(f"      ID: {point.id}")
                if point.payload:
                    payload = point.payload
                    print(f"      도시: {payload.get('city', 'N/A')}")
                    print(f"      법령제목: {payload.get('lawTitle', 'N/A')}")
                    print(f"      조문번호: 제{payload.get('articleNumber', 'N/A')}조")
                    print(f"      조문제목: {payload.get('articleTitle', 'N/A')}")
                    print(f"      키워드 수: {len(payload.get('keywords', []))}")
                    if payload.get('keywords'):
                        print(f"      키워드 샘플: {payload.get('keywords', [])[:5]}...")
                    
                    # 청크 내용 일부 출력
                    chunk = payload.get('chunk', '')
                    if chunk:
                        print(f"      청크 내용 (처음 100자): {chunk[:100]}...")
                else:
                    print("      (페이로드 없음)")
                    
        except Exception as e:
            print(f"   ❌ 스크롤 조회 실패: {e}")
        
        # 3. 특정 ID로 검색
        print("\n3. 특정 ID 검색 테스트")
        try:
            # 첫 번째 문서의 ID로 검색
            if scroll_result[0]:
                first_id = scroll_result[0][0].id
                retrieve_result = client.retrieve(
                    collection_name=collection_name,
                    ids=[first_id],
                    with_payload=True,
                    with_vectors=False
                )
                
                if retrieve_result:
                    point = retrieve_result[0]
                    print(f"   ✅ ID {first_id} 검색 성공")
                    print(f"      페이로드:")
                    payload_str = json.dumps(point.payload, ensure_ascii=False, indent=6)
                    print(f"      {payload_str}")
                else:
                    print("   ❌ 해당 ID의 문서를 찾을 수 없습니다.")
            else:
                print("   ❌ 검색할 문서가 없습니다.")
                
        except Exception as e:
            print(f"   ❌ ID 검색 실패: {e}")
            
    except Exception as e:
        print(f"❌ Qdrant 연결 실패: {e}")

if __name__ == "__main__":
    test_simple_qdrant_search()




