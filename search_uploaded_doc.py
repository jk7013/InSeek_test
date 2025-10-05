import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http import models
import json

# 환경변수 로드
load_dotenv()

def search_uploaded_document():
    """업로드된 문서 검색 및 줄바꿈 확인"""
    
    print("=" * 60)
    print("업로드된 문서 검색 및 줄바꿈 확인")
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
        
        collection_name = "youngin"
        
        print("1. youngin 컬렉션에서 모든 문서 조회")
        
        # 스크롤로 모든 문서 조회
        scroll_result = client.scroll(
            collection_name=collection_name,
            limit=10,
            with_payload=True,
            with_vectors=False
        )
        
        print(f"   ✅ {len(scroll_result[0])}개 문서 발견")
        
        for i, point in enumerate(scroll_result[0], 1):
            print(f"\n   문서 {i}:")
            print(f"      ID: {point.id}")
            print(f"      청크 ID: {point.payload.get('chunkId', 'N/A')}")
            print(f"      도시: {point.payload.get('city', 'N/A')}")
            print(f"      법령제목: {point.payload.get('lawTitle', 'N/A')}")
            print(f"      조문번호: 제{point.payload.get('articleNumber', 'N/A')}조")
            print(f"      조문제목: {point.payload.get('articleTitle', 'N/A')}")
            
            # 청크 내용 확인
            chunk = point.payload.get('chunk', '')
            if chunk:
                print(f"\n      청크 내용 (원본):")
                print(f"      {repr(chunk[:300])}")
                
                print(f"\n      청크 내용 (실제 표시):")
                print(f"      {chunk[:300]}")
                
                # 줄바꿈 개수 확인
                newline_count = chunk.count('\n')
                print(f"\n      줄바꿈 개수: {newline_count}개")
                
                # 각 줄별로 분리해서 표시
                lines = chunk.split('\n')
                print(f"\n      줄별 분리 (처음 10줄):")
                for j, line in enumerate(lines[:10], 1):
                    print(f"         {j:2d}: {repr(line)}")
                
                # JSON으로 저장해서 확인
                print(f"\n      JSON 저장 테스트:")
                test_data = {
                    "id": point.id,
                    "chunk": chunk
                }
                json_str = json.dumps(test_data, ensure_ascii=False, indent=2)
                print(f"      {json_str[:200]}...")
                
            else:
                print("      (청크 내용 없음)")
        
        # 2. 특정 키워드로 검색
        print(f"\n2. '농업' 키워드로 검색")
        try:
            keyword_search = client.query_points(
                collection_name=collection_name,
                query=[0.0] * 768,  # 임시 벡터
                query_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="keywords",
                            match=models.MatchValue(value="농업")
                        )
                    ]
                ),
                limit=1
            )
            
            if keyword_search.points:
                result = keyword_search.points[0]
                print(f"   ✅ '농업' 키워드 검색 성공!")
                print(f"   검색된 ID: {result.id}")
                
                chunk = result.payload.get('chunk', '')
                if chunk:
                    print(f"\n   검색된 문서의 청크 내용:")
                    print(f"   {chunk}")
                    
                    # 줄바꿈 확인
                    print(f"\n   줄바꿈 확인:")
                    print(f"   줄바꿈 개수: {chunk.count('\\n')}개")
                    print(f"   실제 줄바꿈: {chunk.count(chr(10))}개")
                    
            else:
                print(f"   ❌ '농업' 키워드로 검색된 결과가 없습니다.")
                
        except Exception as e:
            print(f"   ❌ 키워드 검색 실패: {e}")
            
    except Exception as e:
        print(f"❌ 검색 실패: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    search_uploaded_document()




