#!/usr/bin/env python3
"""
벡터 업로드 테스트 스크립트
"""
import sys
import logging
import numpy as np
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.services.secure_qdrant_client import get_cloud_client, get_local_client

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_vector_upload():
    """벡터 업로드 테스트"""
    
    print("=" * 60)
    print("📤 벡터 업로드 테스트")
    print("=" * 60)
    
    # 1. 클라우드에 테스트 컬렉션 생성
    logger.info("☁️ 클라우드에 테스트 컬렉션 생성 중...")
    cloud_client = get_cloud_client()
    
    collection_name = "test_vectors"
    
    # 기존 컬렉션 삭제
    cloud_client.delete_collection(collection_name)
    
    # 새 컬렉션 생성
    result = cloud_client.create_collection(collection_name, vector_size=128)
    if not result["success"]:
        logger.error(f"❌ 컬렉션 생성 실패: {result['error']}")
        return False
    
    logger.info("✅ 클라우드 컬렉션 생성 성공!")
    
    # 2. 테스트 벡터 생성
    logger.info("\n🧮 테스트 벡터 생성 중...")
    test_vectors = np.random.rand(10, 128).tolist()  # 10개 벡터, 128차원
    test_payloads = [
        {
            "text": f"테스트 문서 {i+1}",
            "id": i+1,
            "category": "test",
            "content": f"이것은 테스트용 문서 {i+1}번입니다. 법령 데이터 처리 시스템을 테스트하기 위한 샘플 텍스트입니다."
        }
        for i in range(10)
    ]
    
    logger.info(f"✅ {len(test_vectors)}개 벡터 생성 완료")
    
    # 3. 벡터 업로드
    logger.info("\n📤 벡터 업로드 중...")
    try:
        from qdrant_client.http import models
        
        points = [
            models.PointStruct(
                id=i+1,
                vector=test_vectors[i],
                payload=test_payloads[i]
            )
            for i in range(10)
        ]
        
        cloud_client.client.upsert(
            collection_name=collection_name,
            points=points
        )
        
        logger.info("✅ 벡터 업로드 성공!")
        
    except Exception as e:
        logger.error(f"❌ 벡터 업로드 실패: {e}")
        return False
    
    # 4. 검색 테스트
    logger.info("\n🔍 검색 테스트 중...")
    try:
        search_results = cloud_client.client.search(
            collection_name=collection_name,
            query_vector=test_vectors[0],  # 첫 번째 벡터로 검색
            limit=5
        )
        
        logger.info(f"✅ 검색 성공! {len(search_results)}개 결과 반환")
        
        for i, result in enumerate(search_results):
            logger.info(f"  {i+1}. ID: {result.id}, 점수: {result.score:.4f}, 텍스트: {result.payload['text']}")
            
    except Exception as e:
        logger.error(f"❌ 검색 실패: {e}")
        return False
    
    # 5. 컬렉션 정보 조회
    logger.info("\n📊 컬렉션 정보 조회 중...")
    try:
        collection_info = cloud_client.client.get_collection(collection_name)
        logger.info(f"컬렉션 상태: {collection_info.status}")
        logger.info(f"벡터 수: {collection_info.vectors_count}")
        logger.info(f"인덱스 상태: {collection_info.indexed_vectors_count}")
        
    except Exception as e:
        logger.error(f"❌ 컬렉션 정보 조회 실패: {e}")
        return False
    
    # 6. 테스트 컬렉션 삭제
    logger.info("\n🗑️ 테스트 컬렉션 삭제 중...")
    delete_result = cloud_client.delete_collection(collection_name)
    if delete_result["success"]:
        logger.info("✅ 테스트 컬렉션 삭제 완료!")
    else:
        logger.warning(f"⚠️ 컬렉션 삭제 실패: {delete_result['error']}")
    
    logger.info("\n🎉 모든 벡터 업로드 테스트 완료!")
    return True

if __name__ == "__main__":
    success = test_vector_upload()
    
    if success:
        print("\n✅ 벡터 업로드 테스트 성공!")
        sys.exit(0)
    else:
        print("\n❌ 벡터 업로드 테스트 실패!")
        sys.exit(1)




