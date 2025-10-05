import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient

# 환경변수 로드
load_dotenv()

def delete_duplicate_documents():
    """중복으로 업로드된 문서들 삭제"""
    
    print("=" * 60)
    print("중복 문서 삭제")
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
        
        # 삭제할 문서 ID들 수집
        doc_ids_to_delete = []
        for point in scroll_result[0]:
            doc_ids_to_delete.append(point.id)
            print(f"   삭제 대상 ID: {point.id}")
            print(f"   청크 ID: {point.payload.get('chunkId', 'N/A')}")
        
        if not doc_ids_to_delete:
            print("   ❌ 삭제할 문서가 없습니다.")
            return
        
        print(f"\n2. {len(doc_ids_to_delete)}개 문서 삭제 시작")
        
        # 문서들 삭제
        delete_result = client.delete(
            collection_name=collection_name,
            points_selector=doc_ids_to_delete
        )
        
        print(f"   ✅ 삭제 완료!")
        print(f"   삭제된 문서 수: {len(doc_ids_to_delete)}개")
        
        # 삭제 후 확인
        print(f"\n3. 삭제 후 컬렉션 상태 확인")
        scroll_result_after = client.scroll(
            collection_name=collection_name,
            limit=10,
            with_payload=True,
            with_vectors=False
        )
        
        remaining_count = len(scroll_result_after[0])
        print(f"   남은 문서 수: {remaining_count}개")
        
        if remaining_count == 0:
            print("   ✅ 모든 문서가 성공적으로 삭제되었습니다!")
        else:
            print(f"   ⚠️  {remaining_count}개 문서가 남아있습니다.")
            
    except Exception as e:
        print(f"❌ 삭제 실패: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    delete_duplicate_documents()




