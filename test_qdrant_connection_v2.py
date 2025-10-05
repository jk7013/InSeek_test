#!/usr/bin/env python3
"""
Qdrant 기본 연결 테스트 스크립트 (수정된 버전)
"""
import os
import sys
from qdrant_client import QdrantClient
from qdrant_client.http import models
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_qdrant_connection():
    """Qdrant 서버 연결 테스트"""
    
    # 환경변수에서 설정 가져오기
    qdrant_url = os.getenv("QDRANT_URL")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")
    
    if not qdrant_url or not qdrant_api_key:
        logger.error("❌ 환경변수가 설정되지 않았습니다!")
        logger.error("QDRANT_URL과 QDRANT_API_KEY를 설정해주세요.")
        return False
    
    try:
        logger.info("🚀 Qdrant 서버 연결 시도 중...")
        logger.info(f"📍 URL: {qdrant_url}")
        logger.info(f"🔑 API Key: {qdrant_api_key[:20]}...")
        
        # Qdrant 클라이언트 생성 (버전 체크 비활성화)
        client = QdrantClient(
            url=qdrant_url,
            api_key=qdrant_api_key,
            check_compatibility=False  # 버전 체크 비활성화
        )
        
        # 1. 서버 정보 조회
        logger.info("\n📊 서버 정보 조회 중...")
        try:
            collections = client.get_collections()
            logger.info(f"✅ 연결 성공! 총 {len(collections.collections)}개의 컬렉션 발견")
            
            # 2. 기존 컬렉션 목록 출력
            if collections.collections:
                logger.info("\n📋 기존 컬렉션 목록:")
                for collection in collections.collections:
                    logger.info(f"  - {collection.name} (벡터 수: {collection.vectors_count})")
            else:
                logger.info("\n📋 기존 컬렉션이 없습니다.")
                
        except Exception as e:
            logger.error(f"❌ 컬렉션 조회 실패: {e}")
            return False
        
        # 3. 간단한 컬렉션 생성 테스트
        test_collection_name = "test_connection"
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
            
            # 테스트 컬렉션 삭제
            client.delete_collection(test_collection_name)
            logger.info("✅ 테스트 컬렉션 삭제 완료!")
            
        except Exception as e:
            logger.error(f"❌ 테스트 컬렉션 생성 실패: {e}")
            return False
        
        logger.info("\n🎉 모든 테스트 통과! Qdrant 연결이 정상적으로 작동합니다.")
        return True
        
    except Exception as e:
        logger.error(f"❌ Qdrant 연결 실패: {e}")
        logger.error("다음을 확인해주세요:")
        logger.error("1. 네트워크 연결 상태")
        logger.error("2. API 키 유효성")
        logger.error("3. 서버 URL 정확성")
        logger.error("4. API 키 권한 확인")
        return False

def test_api_key_validity():
    """API 키 유효성 간단 테스트"""
    import requests
    
    qdrant_url = os.getenv("QDRANT_URL")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")
    
    logger.info("\n🔍 API 키 유효성 테스트 중...")
    
    try:
        # 간단한 HTTP 요청으로 API 키 테스트
        headers = {
            "api-key": qdrant_api_key,
            "Content-Type": "application/json"
        }
        
        response = requests.get(
            f"{qdrant_url}/collections",
            headers=headers,
            timeout=10
        )
        
        logger.info(f"HTTP 상태 코드: {response.status_code}")
        
        if response.status_code == 200:
            logger.info("✅ API 키가 유효합니다!")
            return True
        elif response.status_code == 403:
            logger.error("❌ API 키가 유효하지 않거나 권한이 없습니다.")
            return False
        else:
            logger.warning(f"⚠️ 예상치 못한 응답: {response.status_code}")
            logger.info(f"응답 내용: {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"❌ API 키 테스트 실패: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🔗 Qdrant 기본 연결 테스트 (수정된 버전)")
    print("=" * 60)
    
    # 1. API 키 유효성 테스트
    api_valid = test_api_key_validity()
    
    if not api_valid:
        print("\n❌ API 키 테스트 실패!")
        sys.exit(1)
    
    # 2. 전체 연결 테스트
    success = test_qdrant_connection()
    
    if success:
        print("\n✅ 테스트 완료: Qdrant 연결 정상!")
        sys.exit(0)
    else:
        print("\n❌ 테스트 실패: 연결 문제 발생!")
        sys.exit(1)



