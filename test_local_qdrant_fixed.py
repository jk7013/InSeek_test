#!/usr/bin/env python3
"""
로컬 Qdrant 연결 테스트 스크립트 (수정된 버전)
"""
import os
import sys
from qdrant_client import QdrantClient
from qdrant_client.http import models
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_local_qdrant():
    """로컬 Qdrant 서버 연결 테스트"""
    
    try:
        logger.info("🚀 로컬 Qdrant 서버 연결 시도 중...")
        logger.info("📍 URL: http://localhost:6333")
        
        # 로컬 Qdrant 클라이언트 생성 (API 키 없이)
        client = QdrantClient(
            url="http://localhost:6333",
            check_compatibility=False
        )
        
        # 1. 서버 정보 조회
        logger.info("\n📊 서버 정보 조회 중...")
        collections = client.get_collections()
        logger.info(f"✅ 연결 성공! 총 {len(collections.collections)}개의 컬렉션 발견")
        
        # 2. 기존 컬렉션 목록 출력
        if collections.collections:
            logger.info("\n📋 기존 컬렉션 목록:")
            for collection in collections.collections:
                # API 버전에 따라 다른 속성 사용
                try:
                    vectors_count = getattr(collection, 'vectors_count', 'N/A')
                    logger.info(f"  - {collection.name} (벡터 수: {vectors_count})")
                except:
                    logger.info(f"  - {collection.name}")
        else:
            logger.info("\n📋 기존 컬렉션이 없습니다.")
        
        # 3. 간단한 컬렉션 생성 테스트
        test_collection_name = "test_local_connection"
        logger.info(f"\n🧪 테스트 컬렉션 '{test_collection_name}' 생성 중...")
        
        try:
            # 기존 테스트 컬렉션이 있으면 삭제
            try:
                client.delete_collection(test_collection_name)
                logger.info("기존 테스트 컬렉션 삭제됨")
            except:
                pass
            
            # 새 테스트 컬렉션 생성
            client.create_collection(
                collection_name=test_collection_name,
                vectors_config=models.VectorParams(
                    size=128,  # 벡터 차원
                    distance=models.Distance.COSINE
                )
            )
            logger.info("✅ 테스트 컬렉션 생성 성공!")
            
            # 4. 벡터 데이터 업로드 테스트
            logger.info("\n📤 벡터 데이터 업로드 테스트 중...")
            import numpy as np
            
            # 테스트 벡터 생성
            test_vectors = np.random.rand(5, 128).tolist()  # 5개 벡터, 128차원
            test_payloads = [
                {"text": f"테스트 문서 {i+1}", "id": i+1}
                for i in range(5)
            ]
            
            client.upsert(
                collection_name=test_collection_name,
                points=[
                    models.PointStruct(
                        id=i+1,
                        vector=test_vectors[i],
                        payload=test_payloads[i]
                    )
                    for i in range(5)
                ]
            )
            logger.info("✅ 벡터 데이터 업로드 성공!")
            
            # 5. 검색 테스트
            logger.info("\n🔍 검색 테스트 중...")
            search_results = client.search(
                collection_name=test_collection_name,
                query_vector=test_vectors[0],  # 첫 번째 벡터로 검색
                limit=3
            )
            logger.info(f"✅ 검색 성공! {len(search_results)}개 결과 반환")
            
            for i, result in enumerate(search_results):
                logger.info(f"  {i+1}. ID: {result.id}, 점수: {result.score:.4f}")
            
            # 6. 컬렉션 정보 조회
            logger.info("\n📊 컬렉션 정보 조회 중...")
            collection_info = client.get_collection(test_collection_name)
            logger.info(f"컬렉션 상태: {collection_info.status}")
            logger.info(f"벡터 수: {collection_info.vectors_count}")
            logger.info(f"인덱스 상태: {collection_info.indexed_vectors_count}")
            
            # 테스트 컬렉션 삭제
            client.delete_collection(test_collection_name)
            logger.info("✅ 테스트 컬렉션 삭제 완료!")
            
        except Exception as e:
            logger.error(f"❌ 테스트 컬렉션 작업 실패: {e}")
            return False
        
        logger.info("\n🎉 모든 테스트 통과! 로컬 Qdrant가 정상적으로 작동합니다.")
        return True
        
    except Exception as e:
        logger.error(f"❌ 로컬 Qdrant 연결 실패: {e}")
        logger.error("다음을 확인해주세요:")
        logger.error("1. Docker Desktop이 실행 중인지")
        logger.error("2. Qdrant 컨테이너가 실행 중인지")
        logger.error("3. 포트 6333이 열려있는지")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🏠 로컬 Qdrant 연결 테스트 (수정된 버전)")
    print("=" * 60)
    
    success = test_local_qdrant()
    
    if success:
        print("\n✅ 테스트 완료: 로컬 Qdrant 연결 정상!")
        sys.exit(0)
    else:
        print("\n❌ 테스트 실패: 연결 문제 발생!")
        sys.exit(1)
