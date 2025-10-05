import os
import json
import uuid
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http import models
from sentence_transformers import SentenceTransformer
import numpy as np

# 환경변수 로드
load_dotenv()

def vectorize_and_index():
    """JSONL 데이터를 벡터화하고 Qdrant에 색인"""
    
    print("=" * 60)
    print("벡터화 및 Qdrant 색인")
    print("=" * 60)
    
    # 환경변수에서 Qdrant 설정 가져오기
    qdrant_url = os.getenv("QDRANT_URL")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")
    
    try:
        # 1. KoSimCSE-roberta 모델 로드
        print("1. KoSimCSE-roberta 모델 로드")
        model = SentenceTransformer('BM-K/KoSimCSE-roberta')
        print("   ✅ 모델 로드 성공!")
        print(f"   벡터 크기: {model.get_sentence_embedding_dimension()}")
        
        # 2. Qdrant 클라이언트 생성
        print("\n2. Qdrant 클라이언트 연결")
        client = QdrantClient(
            url=qdrant_url,
            api_key=qdrant_api_key,
        )
        collection_name = "youngin"
        print("   ✅ Qdrant 연결 성공!")
        
        # 3. JSONL 파일 읽기
        print("\n3. JSONL 파일 읽기")
        jsonl_file = "confluence_processed_MST-1842237.jsonl"
        
        if not os.path.exists(jsonl_file):
            print(f"   ❌ 파일을 찾을 수 없습니다: {jsonl_file}")
            return
        
        documents = []
        with open(jsonl_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    documents.append(json.loads(line.strip()))
        
        print(f"   ✅ {len(documents)}개 문서 로드 완료")
        
        # 4. 첫 번째 문서만 벡터화 및 색인 (테스트)
        print("\n4. 첫 번째 문서 벡터화 및 색인")
        test_doc = documents[0]
        
        # 청크 텍스트를 벡터화
        chunk_text = test_doc['chunk']
        print(f"   청크 텍스트 길이: {len(chunk_text)}자")
        print(f"   청크 내용 (처음 200자):")
        print(f"   {repr(chunk_text[:200])}")
        print(f"   실제 표시:")
        print(f"   {chunk_text[:200]}")
        
        # 벡터 생성
        print("   벡터 생성 중...")
        vector = model.encode(chunk_text).tolist()
        print(f"   ✅ 벡터 생성 완료! 크기: {len(vector)}차원")
        
        # 5. Qdrant에 업로드
        print("\n5. Qdrant에 업로드")
        
        # 고유 ID 생성
        doc_id = str(uuid.uuid4())
        
        # 페이로드 준비
        payload = {
            "city": test_doc['city'],
            "lawTitle": test_doc['lawTitle'],
            "keywords": test_doc['keywords'],
            "lawId": test_doc['lawId'],
            "chunkId": test_doc['chunkId'],
            "department": test_doc['department'],
            "articleNumber": test_doc['articleNumber'],
            "articleSubNumber": test_doc['articleSubNumber'],
            "articleTitle": test_doc['articleTitle'],
            "chunk": test_doc['chunk']
        }
        
        # Qdrant에 포인트 업로드
        client.upsert(
            collection_name=collection_name,
            points=[
                models.PointStruct(
                    id=doc_id,
                    vector=vector,
                    payload=payload
                )
            ]
        )
        
        print(f"   ✅ 문서 업로드 성공!")
        print(f"   문서 ID: {doc_id}")
        print(f"   청크 ID: {test_doc['chunkId']}")
        
        # 6. 업로드된 문서 검색 테스트
        print("\n6. 업로드된 문서 검색 테스트")
        
        # 벡터 검색
        search_result = client.query_points(
            collection_name=collection_name,
            query=vector,
            limit=1
        )
        
        if search_result.points:
            result = search_result.points[0]
            print(f"   ✅ 검색 성공!")
            print(f"   검색된 ID: {result.id}")
            print(f"   유사도 점수: {result.score:.4f}")
            print(f"   도시: {result.payload.get('city')}")
            print(f"   법령제목: {result.payload.get('lawTitle')}")
            print(f"   조문번호: 제{result.payload.get('articleNumber')}조")
            print(f"   조문제목: {result.payload.get('articleTitle')}")
        
        # 7. 키워드 필터 검색 테스트
        print("\n7. 키워드 필터 검색 테스트")
        try:
            keyword_search = client.query_points(
                collection_name=collection_name,
                query=vector,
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
                print(f"   ✅ '농업' 키워드 필터 검색 성공!")
                result = keyword_search.points[0]
                print(f"   검색된 ID: {result.id}")
                print(f"   키워드: {result.payload.get('keywords', [])[:10]}...")
            else:
                print(f"   ⚠️ '농업' 키워드로 검색된 결과가 없습니다.")
                
        except Exception as e:
            print(f"   ⚠️ 키워드 필터 검색 실패: {e}")
        
        # 8. 컬렉션 상태 확인
        print("\n8. 컬렉션 상태 확인")
        collection_info = client.get_collection(collection_name)
        print(f"   컬렉션명: {collection_name}")
        print(f"   벡터 수: {collection_info.vectors_count}")
        print(f"   벡터 크기: {collection_info.config.params.vectors.size}")
        
        print(f"\n✅ 벡터화 및 색인 완료!")
        print(f"   업로드된 문서: 1개")
        print(f"   벡터 크기: {len(vector)}차원")
        print(f"   컬렉션: {collection_name}")
        
    except Exception as e:
        print(f"❌ 벡터화 및 색인 실패: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    vectorize_and_index()
