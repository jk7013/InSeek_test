import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http import models

# 환경변수 로드
load_dotenv()

def create_youngin_collection():
    """youngin 컬렉션 생성"""
    
    print("=" * 60)
    print("Qdrant youngin 컬렉션 생성")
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
        
        print(f"1. 컬렉션 '{collection_name}' 생성 시도")
        
        # 컬렉션이 이미 존재하는지 확인
        try:
            existing_collection = client.get_collection(collection_name)
            print(f"   ⚠️ 컬렉션 '{collection_name}'이 이미 존재합니다.")
            print(f"      벡터 수: {existing_collection.vectors_count}")
            print(f"      벡터 크기: {existing_collection.config.params.vectors.size}")
            return
        except:
            # 컬렉션이 존재하지 않으면 생성
            pass
        
        # 컬렉션 생성
        client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=384,  # 벡터 크기 (일반적으로 384차원)
                distance=models.Distance.COSINE  # 코사인 거리
            )
        )
        
        print(f"   ✅ 컬렉션 '{collection_name}' 생성 성공!")
        
        # 2. 컬렉션 정보 확인
        print(f"\n2. 생성된 컬렉션 정보 확인")
        collection_info = client.get_collection(collection_name)
        print(f"   컬렉션명: {collection_name}")
        print(f"   벡터 크기: {collection_info.config.params.vectors.size}")
        print(f"   거리 함수: {collection_info.config.params.vectors.distance}")
        print(f"   벡터 수: {collection_info.vectors_count}")
        
        # 3. 키워드 필터링을 위한 인덱스 생성
        print(f"\n3. 키워드 필터링 인덱스 생성")
        try:
            client.create_payload_index(
                collection_name=collection_name,
                field_name="keywords",
                field_schema=models.PayloadSchemaType.KEYWORD
            )
            print(f"   ✅ keywords 필드 인덱스 생성 성공!")
        except Exception as e:
            print(f"   ⚠️ keywords 인덱스 생성 실패: {e}")
        
        # 4. 다른 필드들도 인덱스 생성
        index_fields = [
            ("city", models.PayloadSchemaType.KEYWORD),
            ("lawTitle", models.PayloadSchemaType.TEXT),
            ("articleNumber", models.PayloadSchemaType.INTEGER),
            ("articleTitle", models.PayloadSchemaType.KEYWORD),
            ("department", models.PayloadSchemaType.KEYWORD)
        ]
        
        for field_name, field_type in index_fields:
            try:
                client.create_payload_index(
                    collection_name=collection_name,
                    field_name=field_name,
                    field_schema=field_type
                )
                print(f"   ✅ {field_name} 필드 인덱스 생성 성공!")
            except Exception as e:
                print(f"   ⚠️ {field_name} 인덱스 생성 실패: {e}")
        
        # 5. 컬렉션 목록 확인
        print(f"\n4. 전체 컬렉션 목록")
        collections = client.get_collections()
        print(f"   총 {len(collections.collections)}개 컬렉션:")
        for i, collection in enumerate(collections.collections, 1):
            print(f"   {i}. {collection.name}")
        
        print(f"\n✅ youngin 컬렉션 생성 완료!")
        print(f"   이제 용인시 데이터를 업로드할 준비가 되었습니다.")
        
    except Exception as e:
        print(f"❌ 컬렉션 생성 실패: {e}")

if __name__ == "__main__":
    create_youngin_collection()




